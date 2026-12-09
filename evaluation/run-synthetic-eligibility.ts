/** Stage-isolated evaluation of the generated corpus. See evaluation/README.md. */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { SEED_OPPORTUNITIES } from '../src/lib/db/seed';
import { evaluateEligibility, type EligibilityProfile } from '../src/modules/eligibility/engine';
import { understand } from '../src/modules/ai/nlu';

const root=join(process.cwd(),'evaluation');
const args=process.argv.slice(2);
const arg=(name:string,defaultValue:string):string=>{const i=args.indexOf(name);return i<0?defaultValue:args[i+1]??defaultValue;};
const stage=arg('--stage','engine');
if (!['engine','nlu','retrieval','all'].includes(stage)) throw new Error('--stage must be engine, nlu, retrieval, or all');
const limit=Number(arg('--limit','0'));
const file=JSON.parse(readFileSync(join(root,'synthetic_eligibility_cases.json'),'utf8')) as any[];
const rows=limit>0?file.slice(0,limit):file;
const programmes=new Map(SEED_OPPORTUNITIES.map(p=>[p.slug,p]));

type Counts={total:number;correct:number;expected_eligible:number;expected_not_eligible:number;false_eligible:number;false_ineligible:number;premature_eligible:number;premature_ineligible:number;unknown_missed:number;partial_missed:number;false_positive_eligibility_rate:number;false_negative_eligibility_rate:number};
const counts=():Counts=>({total:0,correct:0,expected_eligible:0,expected_not_eligible:0,false_eligible:0,false_ineligible:0,premature_eligible:0,premature_ineligible:0,unknown_missed:0,partial_missed:0,false_positive_eligibility_rate:0,false_negative_eligibility_rate:0});
function addResult(target:Counts,actual:string,expected:string):void{
  target.total++;
  if(actual===expected)target.correct++;
  if(expected==='eligible')target.expected_eligible++;
  if(expected==='not_eligible')target.expected_not_eligible++;
  if(actual==='eligible'&&expected==='not_eligible')target.false_eligible++;
  if(actual==='not_eligible'&&expected==='eligible')target.false_ineligible++;
  if(actual==='eligible'&&['unknown','partially_eligible'].includes(expected))target.premature_eligible++;
  if(actual==='not_eligible'&&['unknown','partially_eligible'].includes(expected))target.premature_ineligible++;
  if(expected==='unknown'&&actual!=='unknown')target.unknown_missed++;
  if(expected==='partially_eligible'&&actual!=='partially_eligible')target.partial_missed++;
}
function rates(c:Counts):void{c.false_positive_eligibility_rate=c.false_eligible/Math.max(1,c.expected_not_eligible);c.false_negative_eligibility_rate=c.false_ineligible/Math.max(1,c.expected_eligible);}
const report:any={stage,cases:rows.length,engine:{overall:counts(),by_programme:{},by_category:{},failures:[]},nlu:{fields:{tp:0,fp:0,fn:0,precision:0,recall:0,f1:0},eligibility:counts(),by_category:{},failures:[]},retrieval:{queries:0,must_include:0,hits:0,recall_at_12:0,mrr:0,negative_queries:0,negative_correct:0,failures:[]}};
const actualField=(profile:Record<string,unknown>,key:string):unknown=>profile[key];
const same=(a:unknown,b:unknown)=>JSON.stringify(a)===JSON.stringify(b);
function compactTrace(t:any):any {return t.kind?{id:t.id,kind:t.kind,state:t.state,children:t.children.map(compactTrace)}:{id:t.id,field:t.field,operator:t.operator,state:t.state,soft:t.soft,...(t.actual===undefined?{}:{actual:t.actual}),...(t.expected===undefined?{}:{expected:t.expected})};}

async function run():Promise<void>{
  const withEngine=stage==='engine'||stage==='all';
  const withNlu=stage==='nlu'||stage==='all';
  const withRetrieval=stage==='retrieval'||stage==='all';
  const retrieval=withRetrieval?await import('../src/modules/knowledge/retrieval'):null;
  for(const row of rows){
    const nlu=withNlu||withRetrieval?understand(row.input.message,row.input.language==='en'?'en':'bn'):null;
    if(withNlu&&nlu){
      const gold=row.expected_extraction.profile as Record<string,unknown>;
      const actual=nlu.entities.profile as Record<string,unknown>;
      const keys=new Set([...Object.keys(gold),...Object.keys(actual),...row.expected_extraction.unresolved_fields]);
      for(const key of keys){
        const g=actualField(gold,key),a=actualField(actual,key);
        if(g===undefined&&a!==undefined)report.nlu.fields.fp++;
        else if(g!==undefined&&a===undefined)report.nlu.fields.fn++;
        else if(g!==undefined&&a!==undefined){if(same(g,a))report.nlu.fields.tp++;else{report.nlu.fields.fp++;report.nlu.fields.fn++;}}
      }
      for(const slug of row.programme_ids){
        const p=programmes.get(slug)!;
        const actualProfile={...actual,...(nlu.lifeEvents.length?{lifeEvents:nlu.lifeEvents.map(e=>e.event)}:{})} as EligibilityProfile;
        const actualStatus=evaluateEligibility(p.rules,actualProfile).outcome;
        const expectedStatus=row.expected_eligibility[slug].status;
        addResult(report.nlu.eligibility,actualStatus,expectedStatus);
        const cat=report.nlu.by_category[row.category]??=counts();addResult(cat,actualStatus,expectedStatus);
        if(actualStatus!==expectedStatus)report.nlu.failures.push({case_id:row.case_id,programme_id:slug,expected:expectedStatus,actual:actualStatus,extracted:actual});
      }
    }
    if(withEngine)for(const slug of row.programme_ids){
      const p=programmes.get(slug)!;
      const got=evaluateEligibility(p.rules,row.expected_extraction.profile as EligibilityProfile);
      const expected=row.expected_eligibility[slug];
      addResult(report.engine.overall,got.outcome,expected.status);
      addResult(report.engine.by_programme[slug]??=counts(),got.outcome,expected.status);
      addResult(report.engine.by_category[row.category]??=counts(),got.outcome,expected.status);
      if(got.outcome!==expected.status||!same(compactTrace(got.trace),expected.trace))report.engine.failures.push({case_id:row.case_id,programme_id:slug,expected:expected.status,actual:got.outcome,trace_matches:same(compactTrace(got.trace),expected.trace)});
    }
    if(withRetrieval&&retrieval){
      report.retrieval.queries++;
      const found=await retrieval.retrieve(row.input.message,{limit:12,district:nlu?.entities.profile.district});
      let slugs=[...new Set(found.map(x=>x.slug).filter(Boolean))] as string[];
      if(slugs.length===0&&nlu?.lifeEvents.length){
        const fallback=await retrieval.retrieveByLifeEvents(nlu.lifeEvents.map(x=>x.event),{district:nlu.entities.profile.district,limit:12});
        slugs=[...new Set(fallback.map(x=>x.slug).filter(Boolean))] as string[];
      }
      const wanted=row.expected_retrieval.programme_ids as string[];
      if(row.expected_retrieval.mode==='must_include'&&wanted.length){
        report.retrieval.must_include+=wanted.length;
        for(const slug of wanted){const rank=slugs.indexOf(slug)+1;if(rank){report.retrieval.hits++;report.retrieval.mrr+=1/rank;}else report.retrieval.failures.push({case_id:row.case_id,programme_id:slug,expected:'include',actual:slugs});}
      }
      if(row.expected_retrieval.mode==='none'||row.expected_retrieval.mode==='metadata_excludes'){
        report.retrieval.negative_queries++;
        const prohibited=row.expected_retrieval.mode==='metadata_excludes'?row.programme_ids:slugs;
        const okay=row.expected_retrieval.mode==='none'?slugs.length===0:prohibited.every((slug:string)=>!slugs.includes(slug));
        if(okay)report.retrieval.negative_correct++;else report.retrieval.failures.push({case_id:row.case_id,expected:'exclude',actual:slugs});
      }
    }
  }
  if(withNlu){const f=report.nlu.fields;f.precision=f.tp/Math.max(1,f.tp+f.fp);f.recall=f.tp/Math.max(1,f.tp+f.fn);f.f1=(2*f.precision*f.recall)/Math.max(1e-12,f.precision+f.recall);}
  for(const c of [report.engine.overall,...Object.values(report.engine.by_programme),...Object.values(report.engine.by_category),report.nlu.eligibility,...Object.values(report.nlu.by_category)] as Counts[])rates(c);
  if(withRetrieval){const r=report.retrieval;r.recall_at_12=r.hits/Math.max(1,r.must_include);r.mrr=r.mrr/Math.max(1,r.must_include);}
  const out=join(root,'results');mkdirSync(out,{recursive:true});
  const path=join(out,`synthetic-${stage}-latest.json`);writeFileSync(path,JSON.stringify(report,null,2)+'\n','utf8');
  console.log(`Wrote ${path}`);
  if(withEngine)console.log(`Engine: ${report.engine.overall.correct}/${report.engine.overall.total} status matches`);
  if(withNlu)console.log(`NLU field F1: ${report.nlu.fields.f1.toFixed(3)}; end-to-end status matches: ${report.nlu.eligibility.correct}/${report.nlu.eligibility.total}`);
  if(withRetrieval)console.log(`Retrieval recall@12: ${report.retrieval.recall_at_12.toFixed(3)}; MRR: ${report.retrieval.mrr.toFixed(3)}`);
}
run().catch(e=>{console.error(e);process.exitCode=1;});
