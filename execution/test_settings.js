const assert=require('assert'),Module=require('module');
let config;const original=Module._load;
Module._load=function(name){if(name==='@rebble/clay')return function(c){config=c;};return original.apply(this,arguments);};
require('../watchface/src/pkjs/index.js');
for(const [key,count] of [['Sport',2],['TimeFormat',3],['Palette',6],['DateFormat',4]]){
 const item=config.find(v=>v.messageKey===key);assert(item);assert.equal(item.options.length,count);
 assert.deepEqual(item.options.map(v=>v.value),Array.from({length:count},(_,i)=>String(i)));
}
console.log('Settings choices passed');
