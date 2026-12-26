(() => {
const $=id=>document.getElementById(id), editor=$("code-editor"), gutter=$("line-gutter");
let latest=null, lastAnalyzedSource=null;
const outputEls={tokens:$("tokens-output"),ast:$("ast-output"),symbols:$("symbols-output"),runtime:$("runtime-output"),tac:$("tac-output"),optimization:$("optimization-output"),codegen:$("codegen-output")};
const examples={
basics:"int apples = 12;\nint oranges = 8;\nint total = apples + oranges;\nprint(total);",
expressions:"int base = 6;\nint height = 7;\nint area = base * height / 2;\nprint(area);",
assignment:"int score = 10;\nscore = score + 5;\nprint(score);",
strings:'string greeting = "Hello, CompilerCraft!";\nchar grade = \'A\';\nprint(greeting);\nprint(grade);',
scopes:"int value = 1;\n{\n    int value = 2;\n    print(value);\n}\nprint(value);",
functions:"int add(int left, int right) {\n    return left + right;\n}\nint total = add(4, 5);\nprint(total);",
control:"int count = 0;\nwhile (count < 3) {\n    count = count + 1;\n}\nif (count == 3) {\n    print(count);\n} else {\n    print(0);\n}",
error:"int value = 4\nprint(value);"
};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function sync(){const n=editor.value.split("\n").length;gutter.textContent=Array.from({length:n},(_,i)=>i+1).join("\n");$("line-count").textContent=n+(n===1?" line":" lines");}
const moduleInfo={
tokens:{title:"Lexical Analyzer",description:"Inspect every lexeme, token category and source position emitted by the lexer.",panel:"Token stream",index:"01"},
ast:{title:"Parser & Abstract Syntax Tree",description:"Explore the parsed program structure and understand how grammar rules form an AST.",panel:"Abstract syntax tree",index:"02"},
symbols:{title:"Symbol Table",description:"Review declared identifiers, data types, values and lexical scope information.",panel:"Identifier and scope registry",index:"03"},
runtime:{title:"Runtime Environment",description:"Inspect program output and the final variable environment produced by execution.",panel:"Execution console",index:"04"},
tac:{title:"Three Address Code",description:"Examine the intermediate representation generated from the parsed program.",panel:"Intermediate representation",index:"05"},
optimization:{title:"Optimization Lab",description:"Compare original and optimized intermediate instructions and review the optimizer's scope.",panel:"Optimization comparison",index:"06"},
codegen:{title:"Code Generation",description:"Inspect the educational stack-machine instructions emitted by the backend.",panel:"Generated instructions",index:"07"},
practice:{title:"Practice Lab",description:"Check your understanding of compiler phases and experiment with the learning workflow.",panel:"Knowledge checks and exercises",index:"08"}
};
function activate(tab){
const overview=tab==="editor";
$("overview-view").hidden=!overview;
$("module-view").hidden=overview;
document.querySelectorAll(".side-link").forEach(b=>b.classList.toggle("active",b.dataset.tab===tab));
if(overview){$("page-title").textContent="Build. Compile. Understand.";$("welcome-copy")?.removeAttribute("hidden");return;}
const info=moduleInfo[tab];if(!info)return;
$("page-title").textContent=info.title;
$("module-title").textContent=info.title;
if(!$("module-code-editor").value.trim() && editor.value.trim())$("module-code-editor").value=editor.value;
$("module-line-gutter").textContent=$("module-code-editor").value.split("\n").map((_,i)=>i+1).join("\n");
$("module-description").textContent=info.description;
$("module-panel-title").textContent=info.panel;
$("module-index").textContent=info.index;
$("module-eyebrow").textContent="COMPILER PHASE / WORKSPACE";
const host=$("module-output-host"),store=$("phase-store");
const current=host.querySelector(".tab-pane[data-pane]");
if(current){current.classList.remove("active");store.appendChild(current);}
const pane=store.querySelector('.tab-pane[data-pane="'+tab+'"]');
if(pane){host.replaceChildren(pane);pane.classList.add("active");}
else{host.replaceChildren();}
$("module-status").textContent=latest?"LATEST COMPILE":"WAITING FOR COMPILE";
$("module-status").className="result-badge "+(latest?"success":"idle");
const source=overview?editor.value:$("module-code-editor").value;
if(source.trim() && source!==lastAnalyzedSource) compile(source,!overview);
}
document.querySelectorAll("[data-tab]").forEach(b=>b.addEventListener("click",()=>activate(b.dataset.tab)));
$("back-overview").addEventListener("click",()=>activate("editor"));
function table(headers,rows){if(!rows.length)return '<p class="muted-note">No results for this phase.</p>';return '<div class="table-scroll"><table class="data-table"><thead><tr>'+headers.map(h=>'<th>'+esc(h)+'</th>').join("")+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';}
function codeBlock(lines){return '<pre class="code-output">'+lines.map((line,i)=>'<span class="code-line"><i>'+String(i+1).padStart(2,"0")+'</i>'+esc(line)+'</span>').join("")+'</pre>';}
function hideEmpty(){document.querySelectorAll(".empty-panel").forEach(x=>x.hidden=true);}
function showError(message){$("compile-error").hidden=false;$("compile-error").textContent=message;$("editor-state").textContent="Compilation failed";$("compile-badge").className="result-badge error";$("compile-badge").innerHTML="<i></i> COMPILATION ERROR";}
function render(data){
latest=data;hideEmpty();$("compile-error").hidden=true;$("editor-state").textContent="Compilation successful";$("compile-badge").className="result-badge success";$("compile-badge").innerHTML="<i></i> COMPILED SUCCESSFULLY";
$("metric-tokens").textContent=data.metrics.tokens;$("metric-statements").textContent=data.metrics.statements;$("metric-symbols").textContent=data.metrics.symbols;
outputEls.tokens.innerHTML=table(["LINE:COLUMN","LEXEME","TOKEN TYPE"],data.tokens.map(t=>["<span class='muted-cell'>"+t.line+":"+t.column+"</span>","<code>"+esc(t.token)+"</code>","<span class='token-tag'>"+esc(t.type)+"</span>"]));
function node(n){if(n.type==="Program")return '<div class="tree-node root-node">Program <small>'+n.body.length+' top-level statement(s) · '+Object.keys(n.functions||{}).length+' function(s)</small></div>'+Object.values(n.functions||{}).map(node).join("")+n.body.map(node).join("");if(n.type==="Function")return '<div class="tree-node"><b>Function</b><span>'+esc(n.return_type)+' '+esc(n.name)+'('+n.params.map(p=>esc(p.datatype)+' '+esc(p.name)).join(", ")+')</span>'+n.body.map(node).join("")+'</div>';if(n.type==="Block")return '<div class="tree-node"><b>Block</b>'+n.body.map(node).join("")+'</div>';if(n.type==="If")return '<div class="tree-node"><b>If / Else</b>'+node(n.condition)+n.then.map(node).join("")+n.else.map(node).join("")+'</div>';if(n.type==="While")return '<div class="tree-node"><b>While</b>'+node(n.condition)+n.body.map(node).join("")+'</div>';if(n.type==="Return")return '<div class="tree-node"><b>Return</b>'+(n.value?node(n.value):"")+'</div>';if(n.type==="Call")return '<div class="tree-node"><b>Call</b><span>'+esc(n.name)+'</span>'+n.args.map(node).join("")+'</div>';if(n.type==="Declaration")return '<div class="tree-node"><b>Declaration</b><span>'+esc(n.datatype)+' '+esc(n.name)+'</span>'+node(n.value)+'</div>';if(n.type==="Assignment")return '<div class="tree-node"><b>Assignment</b><span>'+esc(n.name)+'</span>'+node(n.value)+'</div>';if(n.type==="Print")return '<div class="tree-node"><b>Print</b>'+node(n.value)+'</div>';if(n.type==="Binary")return '<div class="tree-node expression-node"><span>'+esc(n.op)+'</span>'+node(n.left)+node(n.right)+'</div>';if(n.type==="Unary")return '<div class="tree-node"><span>'+esc(n.op)+'</span>'+node(n.value)+'</div>';return '<div class="tree-leaf">'+esc(n.type==="Identifier"?n.name:n.raw??n.value)+'</div>';}
outputEls.ast.innerHTML='<div class="mini-heading">ABSTRACT SYNTAX TREE</div>'+node(data.ast);
outputEls.symbols.innerHTML=table(["IDENTIFIER","DATATYPE","VALUE","SCOPE"],data.symbols.map(s=>["<code>"+esc(s.identifier)+"</code>",esc(s.datatype),"<code>"+esc(s.value)+"</code>","<span class='scope-tag'>"+esc(s.scope)+"</span>"]));
outputEls.runtime.innerHTML='<div class="console"><div class="console-head"><i></i><i></i><i></i><span>PROGRAM OUTPUT</span></div><pre>'+esc(data.output.join("\n")||"Program finished with no printed output.")+'</pre></div><div class="mini-heading">FINAL ENVIRONMENT</div>'+table(["VARIABLE","VALUE"],Object.entries(data.environment).map(([k,v])=>["<code>"+esc(k)+"</code>","<code>"+esc(v)+"</code>"]));
outputEls.tac.innerHTML=codeBlock(data.tac);
outputEls.optimization.innerHTML='<div class="compare-grid"><div><div class="mini-heading">BEFORE</div>'+codeBlock(data.tac)+'</div><div><div class="mini-heading">AFTER · OPTIMIZED IR</div>'+codeBlock(data.optimized_tac)+'</div></div><p class="muted-note">The optimizer folds literal arithmetic and propagates known temporary constants within straight-line regions. It does not rewrite across control-flow boundaries.</p>';
outputEls.codegen.innerHTML='<div class="mini-heading">EDUCATIONAL STACK-MACHINE INSTRUCTIONS</div>'+codeBlock(data.bytecode)+'<p class="muted-note">This output is illustrative bytecode for the supported declaration and print subset; it is not native machine code.</p>';
document.querySelectorAll(".pipeline-step").forEach(x=>x.classList.add("is-complete"));
$("module-status").textContent="LATEST COMPILE";$("module-status").className="result-badge success";
if(!$("module-view").hidden)activate(document.querySelector(".side-link.active")?.dataset.tab||"editor");
}
async function compile(source=editor.value, moduleMode=false){if(!source.trim()){showError("Enter a program before compiling.");return;}lastAnalyzedSource=source;const btn=moduleMode?$("module-run-button"):$("compile-button");btn.disabled=true;btn.textContent="Analyzing…";if(moduleMode){$("module-compile-error").hidden=true;$("module-editor-state").textContent="Running compiler phases…";}else{$("compile-error").hidden=true;$("editor-state").textContent="Running compiler phases…";}try{const res=await fetch("/api/compile",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:source})});const data=await res.json();if(!res.ok||!data.success)throw new Error(data.error||"Compilation failed");render(data);}catch(err){if(moduleMode){$("module-compile-error").hidden=false;$("module-compile-error").textContent=err.message;$("module-editor-state").textContent="Analysis failed";}else showError(err.message);}finally{if(btn){btn.disabled=false;btn.textContent=moduleMode?"Analyze in this module":"Compile & Run";}}}
$("compile-button").addEventListener("click",()=>compile());
$("module-run-button").addEventListener("click",()=>compile($("module-code-editor").value,true));
$("module-example-picker").addEventListener("change",e=>{if(examples[e.target.value]){const value=examples[e.target.value];$("module-code-editor").value=value;$("module-line-gutter").textContent=value.split("\n").map((_,i)=>i+1).join("\n");$("module-editor-state").textContent="Example loaded · ready to analyze";}});
$("module-code-editor").addEventListener("input",()=>{$("module-line-gutter").textContent=$("module-code-editor").value.split("\n").map((_,i)=>i+1).join("\n");$("module-editor-state").textContent="Source changed · ready to analyze";});
$("example-picker").addEventListener("change",e=>{if(examples[e.target.value]){editor.value=examples[e.target.value];sync();editor.focus();}});
$("clear-editor").addEventListener("click",()=>{editor.value="";sync();latest=null;lastAnalyzedSource=null;$("compile-error").hidden=true;$("editor-state").textContent="Editor cleared";$("compile-badge").className="result-badge idle";$("compile-badge").textContent="AWAITING INPUT";document.querySelectorAll(".pipeline-step").forEach((x,i)=>x.classList.toggle("is-current",i===0));});
$("load-expression").addEventListener("click",()=>{editor.value=examples.expressions;sync();activate("editor");});
editor.addEventListener("input",sync);editor.addEventListener("scroll",()=>gutter.scrollTop=editor.scrollTop);editor.addEventListener("keydown",e=>{if(e.key==="Tab"){e.preventDefault();editor.setRangeText("    ",editor.selectionStart,editor.selectionEnd,"end");sync();}});
document.querySelectorAll(".practice-options button").forEach(b=>b.addEventListener("click",()=>{$("practice-feedback").textContent=b.dataset.answer==="b"?"Correct! The lexer converts source characters into a stream of tokens.":"Not quite. The lexer groups source characters into tokens; try again."; $("practice-feedback").className=b.dataset.answer==="b"?"feedback-correct":"feedback-wrong";}));
sync();
if(editor.value.trim())compile();
})();