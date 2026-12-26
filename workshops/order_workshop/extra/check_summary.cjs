const assert=require("node:assert/strict");
const path=require("node:path");
const handlers=[];
const buttons=new Map();
let reply=null,allowed=true;
global.__=x=>x;
global.frappe={ui:{form:{on:(doctype,h)=>handlers.push(h)}},
    model:{can_read:()=>allowed, can_create:()=>false},msgprint:x=>reply=x};
require(path.resolve(process.argv[2]||"extra/summary.js"));
function show(docstatus){
    buttons.clear();
    for(const h of handlers)h.refresh({doc:{docstatus},add_custom_button:(k,fn)=>buttons.set(k,fn)});
    return buttons.get("My Follow Up Summary");
}
(async()=>{
    assert.equal(show(0),undefined);
    allowed=false;assert.equal(show(1),undefined);allowed=true;
    const click=show(1);
    assert.equal(typeof click,"function");
    global.fetch=async(url,options)=>{
        assert.equal(url,"/api/method/order_lab.api.my_queue");
        assert.equal(options.method,"GET");
        return {ok:true,json:async()=>({message:["Today","Soon","Overdue","Soon"].map(bucket=>({bucket}))})};
    };
    await click();
    assert.match(reply.message,/Next two days 2/);assert.match(reply.message,/Today 1/);
    global.fetch=async()=>({ok:true,json:async()=>({message:[]})});
    await click();assert.match(reply.message,/Today 0/);
    global.fetch=async()=>({ok:false});await click();assert.match(reply,/permissions/);
    global.fetch=async()=>{throw new Error("offline")};await click();assert.match(reply,/connection/);
    console.log("Summary UI mock checks passed");
})().catch(err=>{console.error(err);process.exitCode=1});
