var Clay=require('@rebble/clay');
var config=[{type:'heading',defaultValue:'Day Clock'},
{type:'select',messageKey:'Sport',label:'Scoreboard',defaultValue:'0',options:[{label:'Four quarters',value:'0'},{label:'Hockey · three periods',value:'1'}]},
{type:'select',messageKey:'TimeFormat',label:'Actual time',defaultValue:'0',options:[{label:'Watch default',value:'0'},{label:'12 hour',value:'1'},{label:'24 hour',value:'2'}]},
{type:'select',messageKey:'Palette',label:'Colors',defaultValue:'0',options:['Amber','Ice white','Electric blue','Mint','Red','Orchid'].map(function(v,i){return {label:v,value:String(i)};})},
{type:'select',messageKey:'DateFormat',label:'Date',defaultValue:'0',options:[{label:'Off',value:'0'},{label:'YYYY-MM-DD',value:'1'},{label:'MM/DD/YYYY',value:'2'},{label:'DD/MM/YYYY',value:'3'}]},
{type:'text',defaultValue:'The large clock counts down to midnight. Quarters last six hours; hockey periods last eight hours. Seconds update every second.'},
{type:'submit',defaultValue:'Save'}];
var clay=new Clay(config);
