(() => {
const $=id=>document.getElementById(id), editor=$("code-editor"), gutter=$("line-gutter");
let latest=null;
const examples={
basics:"int apples = 12;\nint oranges = 8;\nint total = apples + oranges;\nprint(total);",
expressions:"int base = 6;\nint height = 7;\nint area = base * height / 2;\nprint(area);",
assignment:"int score = 10;\nscore = score + 5;\nprint(score);",
strings:'string greeting = "Hello, CompilerCraft!";\nchar grade = \'A\';\nprint(greeting);\nprint(grade);',
error:"int value = 4\nprint(value);"
};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function sync(){const n=editor.value.split("\n").length;gutter.textContent=Array.from({length:n},(_,i)=>i+1).join("\n");$("line-count").textContent=n+(n===1?" line":" lines");}
function activate(tab){document.querySelectorAll(".output-tab").forEach(b=>b.classList.toggle("active",b.dataset.tab===tab));document.querySelectorAll(".tab-pane").forEach(p=>p.classList.toggle("active",p.dataset.pane===tab));document.querySelectorAll(".side-link").forEach(b=>b.classList.toggle("active",b.dataset.tab===tab));const titles={editor:"Build. Compile. Understand.",tokens:"Lexical Analyzer",ast:"Parser & Abstract Syntax Tree",symbols:"Symbol Table",runtime:"Runtime Environment",tac:"Three Address Code",optimization:"Optimization",codegen:"Code Generation",practice:"Practice Lab"};$("page-title").textContent=titles[tab]||"Compiler Studio";}
document.querySelectorAll("[data-tab]").forEach(b=>b.addEventListener("click",()=>activate(b.dataset.tab)));
function table(headers,rows){if(!rows.length)return '<p class="muted-note">No results for this phase.</p>';return '<div class="table-scroll"><table class="data-table"><thead><tr>'+headers.map(h=>'<th>'+esc(h)+'</th>').join("")+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';}
function codeBlock(lines){return '<pre class="code-output">'+lines.map((line,i)=>'<span class="code-line"><i>'+String(i+1).padStart(2,"0")+'</i>'+esc(line)+'</span>').join("")+'</pre>';}
function hideEmpty(){document.querySelectorAll(".empty-panel").forEach(x=>x.hidden=true);}
function showError(message){$("compile-error").hidden=false;$("compile-error").textContent=message;$("editor-state").textContent="Compilation failed";$("compile-badge").className="result-badge error";$("compile-badge").innerHTML="<i></i> COMPILATION ERROR";}
function render(data){
latest=data;hideEmpty();$("compile-error").hidden=true;$("editor-state").textContent="Compilation successful";$("compile-badge").className="result-badge success";$("compile-badge").innerHTML="<i></i> COMPILED SUCCESSFULLY";
$("metric-tokens").textContent=data.metrics.tokens;$("metric-statements").textContent=data.metrics.statements;$("metric-symbols").textContent=data.metrics.symbols;
$("tokens-output").innerHTML=table(["LINE:COLUMN","LEXEME","TOKEN TYPE"],data.tokens.map(t=>["<span class='muted-cell'>"+t.line+":"+t.column+"</span>","<code>"+esc(t.token)+"</code>","<span class='token-tag'>"+esc(t.type)+"</span>"]));
function node(n){if(n.type==="Program")return '<div class="tree-node root-node">Program <small>'+n.body.length+' statement(s)</small></div>'+n.body.map(node).join("");if(n.type==="Declaration")return '<div class="tree-node"><b>Declaration</b><span>'+esc(n.datatype)+' '+esc(n.name)+'</span>'+node(n.value)+'</div>';if(n.type==="Assignment")return '<div class="tree-node"><b>Assignment</b><span>'+esc(n.name)+'</span>'+node(n.value)+'</div>';if(n.type==="Print")return '<div class="tree-node"><b>Print</b>'+node(n.value)+'</div>';if(n.type==="Binary")return '<div class="tree-node expression-node"><span>'+esc(n.op)+'</span>'+node(n.left)+node(n.right)+'</div>';if(n.type==="Unary")return '<div class="tree-node"><span>'+esc(n.op)+'</span>'+node(n.value)+'</div>';return '<div class="tree-leaf">'+esc(n.type==="Identifier"?n.name:n.raw??n.value)+'</div>';}
$("ast-output").innerHTML='<div class="mini-heading">ABSTRACT SYNTAX TREE</div>'+node(data.ast);
$("symbols-output").innerHTML=table(["IDENTIFIER","DATATYPE","VALUE","SCOPE"],data.symbols.map(s=>["<code>"+esc(s.identifier)+"</code>",esc(s.datatype),"<code>"+esc(s.value)+"</code>","<span class='scope-tag'>"+esc(s.scope)+"</span>"]));
$("runtime-output").innerHTML='<div class="console"><div class="console-head"><i></i><i></i><i></i><span>PROGRAM OUTPUT</span></div><pre>'+esc(data.output.join("\n")||"Program finished with no printed output.")+'</pre></div><div class="mini-heading">FINAL ENVIRONMENT</div>'+table(["VARIABLE","VALUE"],Object.entries(data.environment).map(([k,v])=>["<code>"+esc(k)+"</code>","<code>"+esc(v)+"</code>"]));
$("tac-output").innerHTML=codeBlock(data.tac);
$("optimization-output").innerHTML='<div class="compare-grid"><div><div class="mini-heading">BEFORE</div>'+codeBlock(data.tac)+'</div><div><div class="mini-heading">AFTER · CONSTANT FOLDING</div>'+codeBlock(data.optimized_tac)+'</div></div><p class="muted-note">Conservative constant folding is applied to numeric three-address expressions. This is an educational optimization pass, not a production optimizer.</p>';
$("codegen-output").innerHTML='<div class="mini-heading">EDUCATIONAL STACK-MACHINE INSTRUCTIONS</div>'+codeBlock(data.bytecode)+'<p class="muted-note">This output is illustrative bytecode for the supported declaration and print subset; it is not native machine code.</p>';
document.querySelectorAll(".pipeline-step").forEach(x=>x.classList.add("is-complete"));
activate("tokens");
}
async function compile(){const source=editor.value;if(!source.trim()){showError("Enter a program before compiling.");return;}const btn=$("compile-button");btn.disabled=true;btn.textContent="Compiling…";$("compile-error").hidden=true;$("editor-state").textContent="Running compiler phases…";try{const res=await fetch("/api/compile",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:source})});const data=await res.json();if(!res.ok||!data.success)throw new Error(data.error||"Compilation failed");render(data);}catch(err){showError(err.message);}finally{btn.disabled=false;btn.innerHTML="<span>▶</span> Compile & Run";}}
$("compile-button").addEventListener("click",compile);
$("example-picker").addEventListener("change",e=>{if(examples[e.target.value]){editor.value=examples[e.target.value];sync();editor.focus();}});
$("clear-editor").addEventListener("click",()=>{editor.value="";sync();latest=null;$("compile-error").hidden=true;$("editor-state").textContent="Editor cleared";$("compile-badge").className="result-badge idle";$("compile-badge").textContent="AWAITING INPUT";document.querySelectorAll(".pipeline-step").forEach((x,i)=>x.classList.toggle("is-current",i===0));});
$("load-expression").addEventListener("click",()=>{editor.value=examples.expressions;sync();activate("editor");});
editor.addEventListener("input",sync);editor.addEventListener("scroll",()=>gutter.scrollTop=editor.scrollTop);editor.addEventListener("keydown",e=>{if(e.key==="Tab"){e.preventDefault();editor.setRangeText("    ",editor.selectionStart,editor.selectionEnd,"end");sync();}});
document.querySelectorAll(".practice-options button").forEach(b=>b.addEventListener("click",()=>{$("practice-feedback").textContent=b.dataset.answer==="b"?"Correct! The lexer converts source characters into a stream of tokens.":"Not quite. The lexer groups source characters into tokens; try again."; $("practice-feedback").className=b.dataset.answer==="b"?"feedback-correct":"feedback-wrong";}));
sync();
if(editor.value.trim())compile();
})();