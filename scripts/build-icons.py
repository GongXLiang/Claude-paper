"""Paper Fold 2: explicit, reproducible file marks. No font or runtime dependencies."""
from pathlib import Path
import json,math,re,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import icon_geometry as geo

ROOT=Path(__file__).resolve().parents[1]
COLORS=dict(ink='#817E77',slate='#6D8190',blue='#4D83B5',steel='#6083A0',cyan='#2E88A7',teal='#3C8B87',green='#578B46',olive='#7F8332',amber='#A97416',brown='#A07650',clay='#C26540',rose='#C6605D',magenta='#BE5F8F',plum='#996FA9',indigo='#7677C4',white='#FAF9F6')
def p(d,c,w=1.5,fill=False):
    return f'<path d="{d}" '+(f'fill="{c}"' if fill else f'stroke="{c}" stroke-width="{w}"')+'/>'
def rect(x,y,w,h,c,r=0,stroke=False):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '+(f'stroke="{c}" stroke-width="1.5"' if stroke else f'fill="{c}"')+'/>'
def circ(x,y,r,c,stroke=False):
    return f'<circle cx="{x}" cy="{y}" r="{r}" '+(f'stroke="{c}" stroke-width="1.5"' if stroke else f'fill="{c}"')+'/>'
def svg(b):return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke-linecap="round" stroke-linejoin="round">'+b+'</svg>\n'

# Letterforms are original vector strokes, not embedded font/text. 3×5 em.
LETTERS={
'A':'M0 5 1.5 0 3 5M.5 3.3h2','B':'M0 5V0h1.6Q4 0 2.7 2.4Q4 5 1.6 5ZM0 2.4h2',
'C':'M3 .5Q0-1 0 2.5T3 4.5','D':'M0 0h1Q3 0 3 2.5T1 5H0Z','E':'M3 0H0v5h3M0 2.4h2.3',
'F':'M0 5V0h3M0 2.3h2.3','G':'M3 .6Q0-1 0 2.5T3 4.4V2.6H1.6','H':'M0 0v5M3 0v5M0 2.5h3',
'I':'M.2 0h2.6M1.5 0v5M.2 5h2.6','J':'M0 4Q0 5 1.5 5T3 3.5V0','K':'M0 0v5M3 0 0 2.5 3 5',
'L':'M0 0v5h3','M':'M0 5V0l1.5 2.5L3 0v5','N':'M0 5V0l3 5V0','O':'M1.5 0Q0 0 0 2.5T1.5 5T3 2.5T1.5 0Z',
'P':'M0 5V0h1.5Q3 0 3 1.4T1.5 2.8H0','Q':'M1.5 0Q0 0 0 2.5T1.5 5T3 2.5T1.5 0ZM1.6 3.5 3.5 5.5',
'R':'M0 5V0h1.5Q3 0 3 1.4T1.5 2.8H0M1.5 2.8 3 5','S':'M3 .4Q0-1 0 1.4Q0 2.2 1.5 2.5T3 3.6Q3 6 0 4.6',
'T':'M0 0h3M1.5 0v5','U':'M0 0v3.5Q0 5 1.5 5T3 3.5V0','V':'M0 0 1.5 5 3 0',
'W':'M0 0 .5 5 1.5 2.7 2.5 5 3 0','X':'M0 0 3 5M3 0 0 5','Y':'M0 0 1.5 2.5 3 0M1.5 2.5V5',
'Z':'M0 0h3L0 5h3','0':'M1.5 0Q0 0 0 2.5T1.5 5T3 2.5T1.5 0ZM.3 4 2.7 1','1':'M.3 1 1.5 0v5M.3 5h2.4',
'2':'M0 1Q0 0 1.5 0T3 1.4L0 5h3','3':'M0 .2Q3-1 3 1.2T1.5 2.5Q3 2.5 3 3.8T0 4.8',
'4':'M2.5 5V0L0 3.4h3.5','5':'M3 0H0v2.5h1.5Q3 2.5 3 3.7T0 4.7','6':'M3 .2Q0-1 0 2.5T1.5 5T3 3.5T0 2.5',
'7':'M0 0h3L1 5','8':'M1.5 0Q0 0 0 1.2T1.5 2.5T3 3.8T1.5 5T0 3.8T1.5 2.5T3 1.2T1.5 0Z',
'9':'M0 4.8Q3 6 3 2.5T1.5 0T0 1.5T3 2.5','+':'M0 2.5h3M1.5 1v3','#':'M1 0 .5 5M2.7 0 2.2 5M0 1.7h3.4M0 3.4h3.4'}
def lettering(text,c,x=3,y=4,scale=1,stroke=1.25):
    """Bake the coordinates into the paths; runtime transforms are unnecessary."""
    out=''
    for n,ch in enumerate(text):
        d=LETTERS[ch];tokens=re.findall(r'[A-Za-z]|[-+]?(?:\d*\.\d+|\d+)',d);res=[];cmd=None;ix=0
        for t in tokens:
            if t.isalpha():cmd=t;ix=0;res.append(t);continue
            v=float(t)*scale
            if cmd.isupper():v+= (x+n*4.5*scale if cmd in 'H' or (cmd not in 'V' and ix%2==0) else y)
            res.append(f'{v:.3f}'.rstrip('0').rstrip('.'));ix+=1
        out+=p(' '.join(res),c,stroke)
    return out

ROWS=[]
def group(category,shape,color,items):
    # key|label|mark ; marks intentionally selected, never generated from hashes.
    for item in items.split():
        bits=item.split('|');key=bits[0];label=bits[1].replace('_',' ') if len(bits)>1 else key
        mark=bits[2] if len(bits)>2 else ''
        ROWS.append(dict(kind='extension',key=key,label=label,category=category,shape=shape,color=color,mark=mark,variant=0))

group('Languages','python','blue','py|Python pyi|Python_stub|I pyw|Python_window|W pyx|Cython|X pxd|Cython_declaration|D')
group('Notebooks','notebook','plum','ipynb|Jupyter_notebook rmd|R_Markdown|R jl|Julia|J')
group('Notebooks','quadrants','blue','qmd|Quarto')
group('Languages','hex','blue','c|C h|C_header cpp|C++ hpp|C++_header|++ cc|C++_cc|C cxx|C++_cxx|X hxx|C++_hxx|X mm|Objective_C++|M')
group('Languages','hex','indigo','cs|C_sharp')
group('Languages','hex','green','cu|CUDA cuh|CUDA_header')
group('Languages','punch','plum','f|Fortran_fixed|F for|Fortran_source|FR ftn|Fortran_ftn|FT f90|Fortran_90|90 f95|Fortran_95|95 f03|Fortran_2003|03 f08|Fortran_2008|08 f18|Fortran_2018|18 f23|Fortran_2023|23')
group('Languages','seal','amber','js|JavaScript mjs|JavaScript_ES_module|M cjs|JavaScript_CommonJS|C')
group('Languages','seal','blue','ts|TypeScript mts|TypeScript_ES_module|M cts|TypeScript_CommonJS|C')
group('Languages','orbit','amber','jsx|React_JavaScript|J')
group('Languages','orbit','blue','tsx|React_TypeScript|T')
group('Languages','seal-outline','blue','d.ts|TypeScript_declaration d.mts|TypeScript_module_declaration|M d.cts|TypeScript_CommonJS_declaration|C')
group('Languages','gear','clay','rs|Rust|R')
group('Languages','speed','cyan','go|Go|GO')
group('Languages','cup','clay','java|Java class|JVM_bytecode|C')
group('Languages','gem','rose','rb|Ruby rbs|Ruby_signature|S erb|Embedded_Ruby|E')
group('Languages','oval','indigo','php|PHP phtml|PHP_template|T')
group('Languages','moon','indigo','lua|Lua')
group('Languages','wedge','magenta','kt|Kotlin kts|Kotlin_script|S')
group('Languages','bird','clay','swift|Swift')
group('Languages','steps','rose','scala|Scala sc|Scala_script|SC')
group('Languages','dart','cyan','dart|Dart')
group('Languages','zig','amber','zig|Zig')
group('Languages','bind','plum','hs|Haskell lhs|Literate_Haskell|L')
group('Languages','drop','plum','ex|Elixir exs|Elixir_script|S')
group('Languages','ring','blue','r|R')
group('Languages','matrix','clay','m|MATLAB')
# Each language takes the motif most open-source icon sets already share (Nim's crown,
# OCaml's camel, Erlang's e), redrawn from scratch in the paper palette; no logo artwork is copied.
group('Languages','onion','indigo','pl|Perl pm|Perl_module|M')
group('Languages','e-loop','magenta','erl|Erlang hrl|Erlang_header|H')
group('Languages','star','teal','groovy|Groovy')
group('Languages','crown','amber','nim|Nim nims|Nim_script|S')
group('Languages','fold-v','blue','v|Verilog')
group('Languages','d-moon','rose','d|D')
group('Languages','italic-p','steel','pas|Pascal pp|Pascal_unit|P')
group('Languages','window','blue','vb|Visual_Basic vbs|VB_script|S')
group('Languages','facets','slate','sol|Solidity')
group('Languages','arrows','green','move|Move')
group('Languages','camel','clay','ml|OCaml mli|OCaml_interface|I')
group('Languages','diamond','cyan','fs|F_sharp fsx|F_sharp_script|X')
group('Languages','dip','steel','asm|Assembly s|Assembly_source|S')
# Lisp family: Clojure's green and blue circle; the other dialects share Scheme's lambda.
group('Languages','clojure','green','clj|Clojure cljs|ClojureScript|S cljc|Clojure_common|C edn|EDN|E')
group('Languages','lambda','rose','lisp|Lisp cl|Common_Lisp|C scm|Scheme|S rkt|Racket|R el|Emacs_Lisp|E')
group('Documents','markdown','plum','md|Markdown markdown|Markdown_long mdx|MDX|X')
group('Documents','lines','ink','rst|reStructuredText|R adoc|AsciiDoc|A txt|Text text|Plain_text|TX')
# Specialised formats leave the broad families for the motif the icon sets give them: Org's unicorn, an e-reader
# for EPUB/MOBI, Figma's five pieces, piano keys for MIDI and woven planks for Parquet; JAR/WAR join the Java cup.
group('Documents','unicorn','teal','org|Org')
group('Documents','log','slate','log|Log')
group('Office','word','blue','docx|Word_document doc|Word_legacy|D docm|Word_macro|M dotx|Word_template|T dotm|Word_macro_template|MT odt|OpenDocument_text|O rtf|Rich_text|R pages|Pages|P')
group('Office','excel','green','xlsx|Excel_workbook xls|Excel_legacy|L xlsm|Excel_macro|M xlsb|Excel_binary|B xltx|Excel_template|T ods|OpenDocument_sheet|O numbers|Numbers|N')
group('Office','slides','clay','pptx|PowerPoint ppt|PowerPoint_legacy|L pptm|PowerPoint_macro|M potx|PowerPoint_template|T odp|OpenDocument_slides|O')
group('Documents','pdf','rose','pdf|PDF xps|XPS|X')
group('Documents','ereader','green','epub|EPUB mobi|Mobi|M')
group('Science','tex','teal','tex|LaTeX ltx|LaTeX_source|LT sty|LaTeX_style|ST cls|LaTeX_class|CL')
group('Science','shelf','teal','bib|Bibliography bst|BibTeX_style|S')
group('Web','crest','clay','html|HTML htm|HTML_short|H xhtml|XHTML|X shtml|Server_HTML|S')
group('Web','hash','blue','css|CSS less|Less|LE styl|Stylus|ST')
group('Web','swirl','magenta','scss|SCSS sass|Sass|A')
group('Web','alchemy','rose','pcss|PostCSS')
group('Web','chevron','green','vue|Vue')
group('Web','ribbon','clay','svelte|Svelte')
group('Web','rocket','plum','astro|Astro')
group('Configuration','braces','amber','json|JSON jsonc|JSON_comments|C json5|JSON5|5 jsonl|JSON_lines|L ndjson|Newline_JSON|N geojson|GeoJSON|G webmanifest|Web_manifest|W')
group('Configuration','toml','teal','toml|TOML')
group('Configuration','yaml','magenta','yaml|YAML yml|YML|Y')
group('Configuration','sliders','steel','ini|INI conf|Config|CO cfg|Config_short|CF properties|Properties|P config|Configuration|C')
group('Configuration','wrench','steel','config.js|JavaScript_config config.ts|TypeScript_config|TS config.mjs|ES_module_config|MJ config.cjs|CommonJS_config|CJ config.json|JSON_config|J')
group('Configuration','angle','olive','xml|XML xsd|XML_schema|S xsl|XSL|L xslt|XSLT|T plist|Property_list|P xaml|XAML|X')
group('Configuration','feed','clay','rss|RSS atom|Atom|A')
group('Security','rosette','olive','crt|Certificate pem|PEM|P cer|Certificate_DER|CE p12|PKCS12|12 pfx|PKCS12_archive|PX')
group('Security','key','olive','key|Private_key pub|Public_key|PU asc|ASCII_signature|A gpg|GPG|G')
group('Security','lock','ink','lock|Lockfile lockb|Binary_lockfile|B')
group('Shell','terminal','teal','sh|Shell bash|Bash|B zsh|Zsh|Z fish|Fish|F nu|Nushell|N bat|Batch|BA cmd|Command|C')
group('Shell','slant','blue','ps1|PowerShell psm1|PowerShell_module|M psd1|PowerShell_data|D')
# Tests: lab glass as in Material, vscode-icons and Catppuccin, one vessel per language so shape alone tells them
# apart (Lucide's conical flask, round flask and test tube); Gherkin keeps Cucumber's seeded speech bubble.
group('Testing','flask','blue','test.ts|TypeScript_test test.tsx|TSX_test|X spec.ts|TypeScript_spec|S spec.tsx|TSX_spec|SX')
group('Testing','round-flask','amber','test.js|JavaScript_test test.jsx|JSX_test|X test.mjs|ES_module_test|M spec.js|JavaScript_spec|S spec.jsx|JSX_spec|SX')
group('Testing','tube','blue','test.py|Python_test')
group('Testing','cucumber','green','feature|Gherkin')
group('Images','nib','amber','svg|SVG svgz|Compressed_SVG|Z eps|EPS|E ai|Illustrator|A sketch|Sketch|S')
group('Images','figma','magenta','fig|Figma')
# Images by purpose: the picture every icon set draws, then PNG transparency, GIF playback, BMP pixels,
# the favicon star most sets give ICO, and stacked pages and layers for TIFF and PSD (after Lucide and Phosphor).
group('Images','image','green','jpg|JPEG_short jpeg|JPEG|E webp|WebP|W avif|AVIF|A heic|HEIC|H heif|HEIF|F')
group('Images','checker','teal','png|PNG')
group('Images','image-play','magenta','gif|GIF')
group('Images','pixels','olive','bmp|Bitmap')
group('Images','favicon','amber','ico|Icon')
group('Images','stack','cyan','tif|TIFF_short tiff|TIFF|F')
group('Images','layers','blue','psd|Photoshop')
group('Media','video','rose','mp4|MP4 mov|QuickTime|M webm|WebM|W mkv|Matroska|K avi|AVI|A')
group('Media','audio','plum','mp3|MP3 wav|Wave|W flac|FLAC|F ogg|Ogg|O m4a|M4A|4 aac|AAC|A')
group('Media','piano','plum','mid|MIDI_short midi|MIDI|I')
group('Archives','zip','brown','zip|ZIP tar|Tar|T gz|Gzip|G tgz|Tar_gzip|TG bz2|Bzip2|B xz|XZ|X zst|Zstandard|ZS 7z|7Zip|7 rar|RAR|R whl|Python_wheel|PY tar.gz|Tar_gzip_compound|TZ tar.xz|Tar_xz_compound|TX')
group('Archives','cup','clay','jar|Java_archive|J war|Java_web_archive|W')
group('Data','database','teal','sql|SQL sqlite|SQLite|SL sqlite3|SQLite3|S3 db|Database|D')
group('Data','graph','magenta','graphql|GraphQL gql|GraphQL_short|Q')
group('Data','prism','teal','prisma|Prisma')
group('Data','grid','green','csv|CSV tsv|TSV|T psv|PSV|P feather|Feather|F arrow|Arrow|A')
group('Data','parquet','blue','parquet|Parquet')
# Science data: MATLAB and R saves join their language; NumPy keeps the cube; NetCDF, HDF, pickle, FITS and Zarr have no
# file-icon consensus and take Lucide/Phosphor's globe, hierarchy, jar, telescope and boxes.
group('Science','globe','blue','nc|NetCDF netcdf|NetCDF_long|N')
group('Science','hierarchy','plum','h5|HDF5 hdf5|HDF5_long|5 hdf|HDF|4')
group('Science','cube','cyan','npy|NumPy npz|NumPy_archive|Z')
group('Science','matrix','clay','mat|MATLAB_data|D')
group('Science','ring','blue','rds|R_data|S rdataset|R_dataset|DS')
group('Science','jar','olive','pkl|Pickle pickle|Pickle_long|P')
group('Science','telescope','indigo','fits|FITS fit|FITS_short|T')
group('Science','boxes','cyan','zarr|Zarr')
group('Build','hammer','clay','mk|Make|M')
# Build systems after the shared motifs: Visual Studio's ribbon for solutions and projects, Meson's seeded triangle, Ninja's mask.
group('Build','vs','plum','sln|Solution csproj|C_sharp_project|C# vcxproj|C++_project|C+ fsproj|F_sharp_project|F#')
group('Build','meson','indigo','meson|Meson|M')
group('Build','ninja','slate','ninja|Ninja')
group('Build','delta','blue','cmake|CMake|M')
group('Build','leaf','green','bazel|Bazel|B bzl|Bazel_extension|S')
group('Build','elephant','teal','gradle|Gradle')
# Binaries after Material, Catppuccin, Lucide and Phosphor: a window to run, a cog for shared libraries, 01 for the rest.
group('Build','app','steel','exe|Executable')
group('Build','cog','steel','dll|Dynamic_library so|Shared_object|S dylib|Dynamic_library_Mac|D')
group('Build','binary','steel','bin|Binary o|Object|O obj|Object_Windows|B a|Static_library|A lib|Library|L')
group('Build','notch','indigo','wasm|WebAssembly')
group('Fonts','font','plum','woff2|WOFF2 ttf|TrueType|T otf|OpenType|O woff|WOFF|W')
group('Version control','diff','green','diff|Diff patch|Patch|P')
group('Containers','ship','blue','dockerfile|Dockerfile|D')
group('Languages','chip','blue','pyc|Python_bytecode pyd|Python_extension|D pyo|Python_optimized|O')
group('Languages','snowflake','blue','nix|Nix')
group('Languages','chevrons','cyan','proto|Protocol_Buffers idl|Interface_definition|I thrift|Thrift|T')
group('Configuration','blocks','plum','tf|Terraform tfvars|Terraform_variables|V tfstate|Terraform_state|S hcl|HCL|H')
# Template engines keep the motif the icon sets share; Nunjucks, the JavaScript port of Jinja2, joins Jinja.
group('Web','mustache','amber','hbs|Handlebars mustache|Mustache|M')
group('Web','torii','clay','jinja|Jinja jinja2|Jinja2|2 njk|Nunjucks|N')
group('Web','sprout','green','twig|Twig')
group('Web','pug','brown','pug|Pug')
group('Web','waves','cyan','liquid|Liquid')
group('Web','percent','green','ejs|EJS')
group('Graphics','sphere','cyan','glsl|GLSL vert|Vertex_shader|VE frag|Fragment_shader|FR wgsl|WebGPU_shader|WG hlsl|HLSL|HL shader|Shader|SH')
group('Graphics','mesh','cyan','gltf|glTF glb|Binary_glTF|B stl|STL|S')
# Blender leaves the 3-D models for its own ring, eye and three-pronged tail.
group('Graphics','blender','amber','blend|Blender')
group('Science','ring','blue','rdata|R_workspace|D')
group('Science','cells','steel','dta|Stata sav|SPSS|S')

# Exact filenames take precedence over suffixes. Every entry is explicitly listed.
def names(shape,color,category,items):
    start=len(ROWS);group(category,shape,color,items)
    for r in ROWS[start:]:r['kind']='name'
names('book','blue','Project documents','readme|Readme|R readme.md|Readme_Markdown readme.txt|Readme_text|T readme.rst|Readme_RST|S')
names('scales','olive','Project documents','license|License license.md|License_Markdown|M license.txt|License_text|T licence|Licence|C copying|Copying|CP notice|Notice|N')
names('history','plum','Project documents','changelog.md|Changelog changes.md|Changes|CH history.md|History|H releases.md|Releases|R news.md|News|N')
# Community files after Material, vscode-icons and Catppuccin: the shield for security, a heart for the code of conduct,
# people for contributors, authors and owners, and quotes for the citation.
names('shield','green','Project documents','security.md|Security')
names('heart','rose','Project documents','code_of_conduct.md|Code_of_conduct')
names('user-plus','amber','Project documents','contributing.md|Contributing')
names('people','clay','Project documents','authors|Authors')
names('user-check','olive','Project documents','codeowners|Code_owners')
names('quotes','indigo','Project documents','citation.cff|Citation')
# Git: ignore lists keep the no-entry diamond; the other Git files carry its branch.
names('git','clay','Version control','.gitignore|Git_ignore .git-blame-ignore-revs|Git_blame_ignore|B')
names('git-branch','clay','Version control','.gitattributes|Git_attributes .gitmodules|Git_modules|M .gitkeep|Git_keep|K .mailmap|Git_mailmap|E')
names('ship','blue','Containers','containerfile|Containerfile|C dockerfile|Dockerfile dockerfile.dev|Docker_development|DV dockerfile.prod|Docker_production|PR .dockerignore|Docker_ignore|I compose.yaml|Compose_YAML|CY compose.yml|Compose_YML|CM docker-compose.yml|Docker_Compose_YML|DC docker-compose.yaml|Docker_Compose_YAML|DY')
# Manifests and lockfiles keep their ecosystem's mark and add a role badge, as Catppuccin pairs them (see draw):
# a box for the manifest, a padlock for the lockfile, the cog for setup.cfg, the hammer for setup.py, a list for requirements.
names('package','amber','Packages','package.json|NPM_package')
names('package+lock','amber','Packages','package-lock.json|NPM_lock')
names('gear+box','clay','Packages','cargo.toml|Cargo_package')
names('gear+lock','clay','Packages','cargo.lock|Cargo_lock')
names('speed+box','cyan','Packages','go.mod|Go_module')
names('speed+lock','cyan','Packages','go.sum|Go_checksums')
names('gem+box','rose','Packages','gemfile|Ruby_gems')
names('gem+lock','rose','Packages','gemfile.lock|Ruby_lock')
names('oval+box','indigo','Packages','composer.json|Composer')
names('oval+lock','indigo','Packages','composer.lock|Composer_lock')
names('dart+box','cyan','Packages','pubspec.yaml|Dart_package')
names('python+box','blue','Packages','pyproject.toml|Python_project')
names('python+cog','blue','Packages','setup.cfg|Python_setup_config')
names('python+hammer','blue','Packages','setup.py|Python_setup')
names('python+list','blue','Packages','requirements.txt|Python_requirements')
# Package managers whose own marks are pictures take them, as the icon sets do: Yarn's cat, pnpm's tiles,
# Bun's bun, Deno's dinosaur, Maven's feather, Poetry's fan and uv's squared U.
names('poetry','indigo','Packages','poetry.lock|Poetry_lock')
names('uv','magenta','Packages','uv.lock|UV_lock')
names('cat','cyan','Packages','yarn.lock|Yarn_lock')
names('tiles','amber','Packages','pnpm-lock.yaml|PNPM_lock')
names('bun','brown','Packages','bun.lock|Bun_lock bun.lockb|Bun_binary_lock|B')
names('deno','ink','Packages','deno.json|Deno deno.jsonc|Deno_comments|C')
names('feather','clay','Packages','pom.xml|Maven')
# .env files take the tuning panel (Material, Catppuccin); keys stay with the keys.
names('tune','olive','Environment','.env|Environment .env.local|Local_environment|L .env.development|Development_environment|D .env.production|Production_environment|P .env.test|Test_environment|T .env.example|Example_environment|X .envrc|Direnv|R')
# Agent files without a vendor mark of their own share a robot head (Material, Symbols).
names('robot','clay','Agents','agents.md|Agent_instructions agent.md|Agent_instruction|AG .windsurfrules|Windsurf_rules|W llms.txt|LLM_index|L orca-plugin.json|Orca_plugin|O')
names('spark','clay','Agents','claude.md|Claude_instructions')
names('sparkle','blue','Agents','gemini.md|Gemini_instructions')
names('goggles','slate','Agents','copilot-instructions.md|Copilot_instructions')
names('cut-cube','ink','Agents','.cursorrules|Cursor_rules')
names('wrench','steel','Tooling','.babelrc|Babel|B')
# Compiler options: the TS/JS seal with the shared-library cog as a badge.
names('seal+cog','blue','Tooling','tsconfig.json|TypeScript_options')
names('seal+cog','amber','Tooling','jsconfig.json|JavaScript_options')
names('bolt','indigo','Tooling','vite.config.ts|Vite_TypeScript vite.config.js|Vite_JavaScript|J')
names('n-ring','ink','Tooling','next.config.ts|Next_TS next.config.js|Next_JS|J next.config.mjs|Next_ES_module|M')
names('broom','steel','Tooling','.editorconfig|Editor_config biome.json|Biome|BI .ruff.toml|Ruff|RF ruff.toml|Ruff_config|RC')
names('hex-ring','plum','Tooling','eslint.config.js|ESLint_config_JS eslint.config.mjs|ESLint_ES_module|M .eslintrc|ESLint|R')
names('bars','teal','Tooling','.prettierrc|Prettier')
names('pin','steel','Tooling','.tool-versions|Tool_versions .nvmrc|Node_version|N .python-version|Python_version|P rust-toolchain.toml|Rust_toolchain|R')
names('sliders','steel','Tooling','.npmrc|NPM_config|N')
names('tube','blue','Testing','pytest.ini|Pytest|P tox.ini|Tox|T')
names('hammer','clay','Build','makefile|Makefile gnumakefile|GNU_Make|GM justfile|Just|J taskfile.yml|Taskfile|T build|Build|B')
names('meson','indigo','Build','meson.build|Meson_build')
names('delta','blue','Build','cmakelists.txt|CMake_lists')
names('leaf','green','Build','build.bazel|Bazel_build')
names('elephant','teal','Build','build.gradle|Gradle_build|B build.gradle.kts|Gradle_Kotlin|K')
names('fox','clay','CI','.gitlab-ci.yml|GitLab_CI')
names('loop','green','CI','.travis.yml|Travis|T jenkinsfile|Jenkins|J azure-pipelines.yml|Azure_pipeline|A')
names('snowflake+lock','blue','Packages','flake.lock|Nix_lock')
names('python+lock','blue','Packages','pipfile.lock|Pipenv_lock')

for row in ROWS:
    if row['kind']=='extension' and row['key']=='jl':row.update(category='Languages',shape='julia',mark='')

# Files that belong to a tool or format drawn above but would show a blank page or a generic mark. They share its SVG
# and need no art. Only keys listed here may do so; check-theme.py keeps every other mapping on a file of its own.
# Existing mark -> files that share it; "*." marks a suffix. Drop entries here first if a new mark needs one of the 512 slots.
ALIASES={
    'agents.md':'skill.md .mcp.json mcp.json',
    # The same tool under another file name.
    'eslint.config.js':'eslint.config.ts',
    '.eslintrc':'.eslintrc.json',
    '.prettierrc':'.prettierrc.json prettier.config.js .prettierignore',
    'vite.config.ts':'vite.config.mts',
    'biome.json':'biome.jsonc',
    'tsconfig.json':'tsconfig.app.json tsconfig.node.json tsconfig.base.json',
    'taskfile.yml':'taskfile.yaml',
    'justfile':'.justfile *.just',
    'jenkinsfile':'*.jenkinsfile',
    'containerfile':'*.containerfile',
    '.env':'*.env',
    '.env.example':'.env.sample',
    '.nvmrc':'.node-version',
    'go.mod':'go.work',
    'pyproject.toml':'pipfile',
    '*.gradle':'gradlew',
    'pom.xml':'mvnw',
    # The same language or format.
    '*.sh':'.profile',
    '*.bash':'.bashrc .bash_profile',
    '*.zsh':'.zshrc .zshenv .zprofile',
    '*.rb':'fastfile appfile podfile rakefile *.podspec',
    '*.py':'snakefile *.smk',
    '*.v':'*.sv *.svh *.vh',
    '*.java':'*.jsp',
    '*.rmd':'*.rmarkdown',
    '*.plist':'*.entitlements',
    # The closest picture: a flow chart, a drawing, a lambda and a text document.
    '*.h5':'*.mmd *.mermaid',
    '*.svg':'*.excalidraw',
    '*.lisp':'*.lean',
    '*.txt':'*.typ',
}

# Variant tags. The most common file of a family carries no tag; its variants carry
# a bottom-right tag. The glyph is cut back from the tag by a hairline gap that is
# baked into the path data (masks and clip paths are not allowed). Glyphs whose
# identity sits near that corner first move toward the top-left:
# (x scale, y scale, x offset, y offset, stroke scale).
TAG_GAP=.6
TAGGED={'hex','python','markdown','word','excel','slides','cup','gem','steps','sliders','angle','key','terminal','slant','nib','image','video','audio','database','grid','cube','hammer','diff','ship','mesh','book','scales','history','package','hash','lines','tex','wrench','broom','pin','font','loop','rosette','sphere','onion','e-loop','crown','italic-p','window','camel','diamond','dip',
        'bolt','n-ring','hex-ring','delta','leaf','elephant','wedge','bind','blocks','graph','feed','crest','swirl','mustache','torii','stack',
        'flask','round-flask','tube','globe','hierarchy','jar','telescope','cells','shelf','clojure','lambda','chevrons','cog','binary',
        'bun','deno','vs','meson','ereader','piano',
        'lock','zip','chip','oval','drop','git','git-branch','robot','seal-outline','tune'}
SHRINK=(.8,.8,.2,.2,.9)
TAG_LAYOUT={**dict.fromkeys(('hex','markdown','word','excel','slides','wrench','font','rosette','sphere','audio','video','image','mesh','ship','cube','history','book','package','scales','cup','gem','steps','database','onion','e-loop','crown','italic-p','window','camel','diamond','dip',
                            'bolt','n-ring','hex-ring','delta','leaf','elephant','wedge','bind','blocks','graph','feed','crest','swirl','mustache','torii','seal','stack',
                            'flask','round-flask','tube','globe','hierarchy','jar','telescope','cells','shelf','clojure','lambda','chevrons','cog','binary','matrix',
                            'bun','deno','vs','meson','ereader','piano',
                            'lock','zip','chip','oval','drop','git','git-branch','robot','seal-outline','tune','key'),SHRINK),
            'python':(.78,.78,.1,.1,.9),'ring':(.76,.76,.1,.1,.9),'angle':(.74,.74,.2,.3,.95),'tex':(.74,.74,.3,-1.6,.92)}
# A tag may hide at most this share of a glyph's painted area (currently ≤ 0.29).
TAG_MAX_LOSS=.33
TAG_LOSS={}
def tag(row,base):
    m=row['mark'];one=len(m)==1;s=1 if one else .84
    tw=3*s+4.5*s*(len(m)-1);w=tw+(2.4 if one else 2);h=7 if one else 6.6;x,y=16-w,16-h
    if row['shape'] in TAG_LAYOUT:base=geo.transform(base,*TAG_LAYOUT[row['shape']])
    cut=geo.knockout(base,x,y,TAG_GAP);loss=TAG_LOSS[(row['kind'],row['key'])]=1-geo.ink(cut)/geo.ink(base)
    assert loss<=TAG_MAX_LOSS,f"Tag hides {loss:.0%} of {row['key']}; move it with TAG_LAYOUT"
    return cut+rect(geo.fmt(x),geo.fmt(y),geo.fmt(w),geo.fmt(h),COLORS[row['color']],1.2)+lettering(m,COLORS['white'],x+(w-tw)/2,y+(h-5*s)/2,s,1.2 if one else 1.1)

# C family: solid hexagons are sources, outlined hexagons are headers; the letters name
# the language. C++ crosses have long vertical arms so they stay two crosses at 16 px.
HEX=[(4,1.5),(12,1.5),(15,8),(12,14.5),(4,14.5),(1,8)]
HEX_KIND={'c':'C','h':'H','cpp':'C++','hpp':'H','cc':'C++','cxx':'C++','hxx':'H','mm':'C++','cs':'C#','cu':'CU','cuh':'CUH'}
def poly(pts):return 'M'+' '.join(f'{geo.fmt(x)} {geo.fmt(y)}' for x,y in pts)+'Z'
def tint(pts,c,a=.55):return f'<path d="{poly(pts)}" fill="{c}" fill-opacity="{a}"/>'
MD_ARROW=[(4.3,.9),(8,3.3),(11.7,.9),(11.7,8.4),(14.7,8.4),(8,15.2),(1.3,8.4),(4.3,8.4)]
STAR=[(8+r*math.cos(math.radians(36*k-90)),8.7+r*math.sin(math.radians(36*k-90))) for k in range(10) for r in [(7.3,3.05)[k%2]]]
CROWN=poly([(1.9,12.6),(1.3,5.2),(5.1,8.3),(8,3.1),(10.9,8.3),(14.7,5.2),(14.1,12.6)])
# Solidity: two offset bands of facets; None is solid, numbers are the translucent faces.
FACETS=[([(2.2,7.2),(4.8,1.1),(7.4,7.2)],None),([(4.8,1.1),(10.6,1.1),(7.4,7.2)],.55),([(7.4,7.2),(10.6,1.1),(13.2,7.2)],None),
        ([(2.8,8.8),(8.6,8.8),(5.4,14.9)],.55),([(5.4,14.9),(8.6,8.8),(11.2,14.9)],None),([(8.6,8.8),(13.8,8.8),(11.2,14.9)],.55)]
ARROW_HEADS=[[(8,.7),(11,3.9),(5,3.9)],[(15.3,8),(12.1,11),(12.1,5)],[(8,15.3),(5,12.1),(11,12.1)],[(.7,8),(3.9,5),(3.9,11)]]
def pol(cx,cy,r,a):return (cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)))
def seg(a,b):return f'M{geo.fmt(a[0])} {geo.fmt(a[1])}L{geo.fmt(b[0])} {geo.fmt(b[1])}'
SPARK=[(0,7),(31,5.8),(59,6.6),(91,6),(120,7.1),(149,5.7),(181,6.7),(211,6.1),(239,7),(270,5.8),(301,6.5),(329,6.1)]
BOLT=[(10.4,.7),(2.7,9.2),(7.5,9.2),(5.6,15.3),(13.3,6.6),(8.5,6.6)]
KOTLIN=[(1.3,1.3),(14.7,1.3),(8.1,8),(14.7,14.7),(1.3,14.7)]
PRETTIER=[(2.4,1.2,8.6,'teal'),(2.4,10.9,14.8,'amber'),(6.1,3.7,12.3,'rose'),(9.8,3.7,6.2,'plum'),(9.8,8.5,14.8,'teal'),(13.5,1.2,9.8,'amber')]
CMAKE=[([(8,1),(.9,14.8),(9.1,10.6)],'blue'),([(8,1),(9.1,10.6),(15.1,14.8)],'rose'),([(.9,14.8),(15.1,14.8),(9.1,10.6)],'green')]
# Bazel: two light diamonds over the solid stack; Haskell: >λ= with the outer pieces one step lighter.
LEAF=[[(8+(x-8)*1.09,8+(y-8)*1.09) for x,y in s] for s in ([(4.8,1.6),(8,4.8),(4.8,8),(1.6,4.8)],[(11.2,1.6),(14.4,4.8),(11.2,8),(8,4.8)],
      [(1.6,4.8),(4.8,8),(8,4.8),(11.2,8),(14.4,4.8),(14.4,8),(11.2,11.2),(8,14.4),(4.8,11.2),(1.6,8)])]
HASKELL=[([(.6,13.2),(4.2,8),(.6,2.8),(3.4,2.8),(7,8),(3.4,13.2)],.7),([(4.4,13.2),(8,8),(4.4,2.8),(7.2,2.8),(14.4,13.2),(11.6,13.2),(9.4,10.02),(7.2,13.2)],None),
         ([(10.5,5.9),(15.4,5.9),(15.4,7.6),(11.68,7.6)],.7),([(12.5,8.9),(15.4,8.9),(15.4,10.6),(13.68,10.6)],.7)]
PRISM=[(8.6,.9),(14.2,12.4),(6.4,15.1),(2.2,10.6)];PRISM_FACE=[(6.9,13.2),(8.8,3.6),(12.6,11.9)]
# Web: round JSON braces, the HTML crest, the JS/TS seal letters, a mirrored mustache and a pug cut through one colour.
BRACES='M5.3 1.7Q3.5 1.7 3.5 3.5V6.2Q3.5 8 1.4 8Q3.5 8 3.5 9.8V12.5Q3.5 14.3 5.3 14.3M10.7 1.7Q12.5 1.7 12.5 3.5V6.2Q12.5 8 14.6 8Q12.5 8 12.5 9.8V12.5Q12.5 14.3 10.7 14.3'
CREST=[(1.6,1.2),(14.4,1.2),(13.3,12.6),(8,14.9),(2.7,12.6)]
SEAL_TEXT={'amber':'JS','blue':'TS'}
MUSTACHE=('M8 6.5C9.7 4.4 12.2 4.6 13.2 6.7C13.7 7.7 14.5 7.8 15.1 6.3C16 9.7 14 11.8 11.4 11.3C9.8 11 8.9 10.1 8 10.7Z',
          'M8 6.5C6.3 4.4 3.8 4.6 2.8 6.7C2.3 7.7 1.5 7.8 .9 6.3C0 9.7 2 11.8 4.6 11.3C6.2 11 7.1 10.1 8 10.7Z')
PUG=('M8 3.3C12.3 3.3 14.6 6.1 14.6 9.4C14.6 12.9 11.7 15 8 15C4.3 15 1.4 12.9 1.4 9.4C1.4 6.1 3.7 3.3 8 3.3Z'
     'M6.25 7.8A1.25 1.25 0 1 0 3.75 7.8A1.25 1.25 0 1 0 6.25 7.8ZM12.25 7.8A1.25 1.25 0 1 0 9.75 7.8A1.25 1.25 0 1 0 12.25 7.8Z')
PUG_EARS='M1.2 4.6C1.4 3 2.8 2.3 5.6 3.1L4 7.4C2.3 7.1 1.1 6.1 1.2 4.6ZM14.8 4.6C14.6 3 13.2 2.3 10.4 3.1L12 7.4C13.7 7.1 14.9 6.1 14.8 4.6Z'
# Images: the shared picture (frame, two peaks, sun) and the favicon star.
PY_TOP='M12 3.5H6a2.25 2.25 0 0 0 0 4.5h2';PY_BOTTOM='M8 8h2a2.25 2.25 0 0 1 0 4.5H3.75'
def photo(c):return rect(1,1.5,14,13,c,1.5,True)+p('M2 12 6 7 9 10l2-2 3 4Z',c,fill=True)+circ(11.5,4.5,1.5,c)
FAVICON_STAR=[(8+r*math.cos(math.radians(36*k-90)),8.5+r*math.sin(math.radians(36*k-90))) for k in range(10) for r in [(4.7,1.95)[k%2]]]
# Community files: one closing quote mark at x, a person, a heart.
def quote(x):return (f'M{geo.fmt(x+1.9)} 6.2A2.7 2.7 0 1 1 {geo.fmt(x+7.3)} 6.2C{geo.fmt(x+7.3)} 9.6 {geo.fmt(x+5.8)} 12.1 {geo.fmt(x+3.2)} 13.2'
                     f'L{geo.fmt(x+2.6)} 12C{geo.fmt(x+4.2)} 11 {geo.fmt(x+5)} 10 {geo.fmt(x+5.2)} 8.85A2.7 2.7 0 0 1 {geo.fmt(x+1.9)} 6.2Z')
def person(c):return circ(6,4.9,2.9,c)+p('M.9 15C.9 11.6 3.2 9.3 6 9.3S11.1 11.6 11.1 15Z',c,fill=True)
HEART='M8 14.5C6.5 13.3 1.1 9.8 1.1 5.6C1.1 3.3 2.8 1.6 5 1.6C6.4 1.6 7.4 2.4 8 3.5C8.6 2.4 9.6 1.6 11 1.6C13.2 1.6 14.9 3.3 14.9 5.6C14.9 9.8 9.5 13.3 8 14.5Z'
# Science and tools: a telescope tube widening toward its lens, a leaning book, GitLab's fox, half of the protobuf hexagon.
def tube_quad(a,b,ra,rb):
    dx,dy=b[0]-a[0],b[1]-a[1];n=math.hypot(dx,dy);nx,ny=-dy/n,dx/n
    return [(a[0]-nx*ra,a[1]-ny*ra),(b[0]-nx*rb,b[1]-ny*rb),(b[0]+nx*rb,b[1]+ny*rb),(a[0]+nx*ra,a[1]+ny*ra)]
TELESCOPE=tube_quad((2.2,9.6),(13.6,4.2),1.3,2.1)
LEANING_BOOK=[(13.57,13.1),(15.5,12.6),(13.5,5.2),(11.5,5.7)]
FOX=[(.9,9),(2.2,1.5),(5.2,6.2),(10.8,6.2),(13.8,1.5),(15.1,9),(8,14.6)]
PROTO=[(6.6,1.2),(4.1,1.2),(.7,8),(4.1,14.8),(6.6,14.8),(6.6,12.4),(5.5,12.4),(3.3,8),(5.5,3.6),(6.6,3.6)]
# Project files: the shared-library cog (also a badge on the TS/JS seal), Yarn's sitting cat, Deno's dinosaur,
# the Visual Studio ribbon with its two cut-outs, Org's unicorn and the three half-pills of Figma.
# A counter-clockwise circle inside a clockwise outline is a hole under the nonzero rule.
COG_TEETH=((-23,5.1),(-12.5,7.1),(12.5,7.1),(23,5.1))
def hole(cx,cy,r):return f'M{geo.fmt(cx+r)} {geo.fmt(cy)}A{geo.fmt(r)} {geo.fmt(r)} 0 1 0 {geo.fmt(cx-r)} {geo.fmt(cy)}A{geo.fmt(r)} {geo.fmt(r)} 0 1 0 {geo.fmt(cx+r)} {geo.fmt(cy)}Z'
def cog(c,cx=8,cy=8,s=1):return p(poly([pol(cx,cy,r*s,45*k+da) for k in range(8) for da,r in COG_TEETH])+hole(cx,cy,2.3*s),c,fill=True)
CAT=('M8.9 .9L10.2 2.4 12.6 1.2 12.9 3.6C13.8 5.4 13.2 6.8 12.2 7.4C12.8 9.6 12.9 12.2 12.6 14.6H5.4'
     'C3.6 14.6 3.2 12.4 3.9 10.6C4.6 8.6 6.4 7.2 8.4 6.6C8.1 5.4 8.2 4 8.7 3Z')
DINO=('M5 14.1C4.5 11 5.2 8.4 6.6 6.8C6.2 4.8 7.6 3.2 9.6 3.2C11.6 3.2 13 4.4 12.8 5.8C12.6 6.8 11.6 7.2 10.4 7'
      'C9.4 6.9 8.8 7.6 8.9 8.8C9 10.6 9.8 12.6 11.2 14Z')
VS=[(1.2,10.9),(1.2,5.1),(3.4,4.2),(6.4,6.6),(11.8,1.2),(14.8,2.8),(14.8,13.2),(11.8,14.8),(6.4,9.4),(3.4,11.8)]
VS_HOLES=[[(11.8,5.2),(8.6,8),(11.8,10.8)],[(3.4,6.7),(3.4,9.3),(4.9,8)]]
UNICORN=('M12.6 14.8C13.4 11.2 13.6 7.4 11.6 5.2L12.4 2.2 10.4 4.2C8.4 4.4 6.2 5.6 4.6 7.6L2.2 10.4'
         'C1.6 11.2 2 12.2 2.9 12.1L5.6 11.6C6.8 11.8 7.4 12.8 7.4 14.8Z')
FIGMA=(('M8 1.4H5.8A2.2 2.2 0 0 0 5.8 5.8H8Z','clay'),('M8 1.4H10.2A2.2 2.2 0 0 1 10.2 5.8H8Z','rose'),('M8 5.8H5.8A2.2 2.2 0 0 0 5.8 10.2H8Z','plum'))
# PHP's oval with the lower-case italic word; Git's diamond; the hammer of the build family.
PHP_OVAL='M8 2.2C12.9 2.2 15.6 4.7 15.6 8S12.9 13.8 8 13.8 .4 11.3 .4 8 3.1 2.2 8 2.2Z'
PHP_WORD=('M3.55 6.4 2.55 11.1M3.35 7.25Q3.95 6.35 4.9 6.35Q6.05 6.35 5.85 7.55Q5.6 9.05 4.15 9.05Q3.45 9.05 3.05 8.6'
          'M7.95 4.75 6.75 9.05M7.3 7.1Q7.95 6.35 8.8 6.35Q9.75 6.35 9.55 7.4L9.2 9.05'
          'M11.4 6.4 10.4 11.1M11.2 7.25Q11.8 6.35 12.75 6.35Q13.9 6.35 13.7 7.55Q13.45 9.05 12 9.05Q11.3 9.05 10.9 8.6')
GIT='M8 .8 15.2 8 8 15.2 .8 8Z'
HAMMER='M3 1h7l4 4-3 3-2-2-7 9-2-2 7-9-2-1z'
# Project-file badges take the corner the TS/JS seal's cog uses; the ecosystem mark shrinks toward the top-left.
# Rust and Go keep the letters their marks carry.
BADGE_R=7.1*.47;BADGE_O=15.85-BADGE_R;BADGE_AT=BADGE_O-BADGE_R
BADGE_BASE_MARK={'gear':'R','speed':'GO'}
def badge_box(c):
    cx,cy,r=12.6,12.55,3.3;e=[pol(cx,cy,r*.78,a) for a in (210,-30,90)]
    y=(f'M{geo.fmt(e[0][0])} {geo.fmt(e[0][1])}L{geo.fmt(cx)} {geo.fmt(cy)}L{geo.fmt(e[1][0])} {geo.fmt(e[1][1])}'
       f'M{geo.fmt(cx)} {geo.fmt(cy)}L{geo.fmt(e[2][0])} {geo.fmt(e[2][1])}')
    return p(poly([pol(cx,cy,r,a) for a in (-90,-30,30,90,150,210)]),c,fill=True)+p(y,COLORS['white'],.8)
BADGES={'box':badge_box,
        'lock':lambda c:p('M11.3 12.4V11.4A1.5 1.5 0 0 1 14.3 11.4V12.4',c,1.2)+rect(10.1,12.1,5.4,3.75,c,.9),
        'cog':lambda c:cog(c,BADGE_O,BADGE_O,.47),
        'hammer':lambda c:geo.transform(p(HAMMER,c,fill=True),.44,.44,9.2,9.0,.44),
        'list':lambda c:''.join(circ(10.5,y,.8,c) for y in (10.4,12.75,15.1))+p('M12.3 10.4H15.5M12.3 12.75H15.5M12.3 15.1H14.6',c,1.3)}
def arc_c(cx,cy,r,c,w,opening=48):
    a=math.radians(opening);x=cx+r*math.cos(a);dy=r*math.sin(a)
    return p(f'M{geo.fmt(x)} {geo.fmt(cy-dy)}A{geo.fmt(r)} {geo.fmt(r)} 0 1 0 {geo.fmt(x)} {geo.fmt(cy+dy)}',c,w)
def cross(x,c,kh=2,kv=2.8,w=1.15):return p(f'M{geo.fmt(x-kh/2)} 8h{geo.fmt(kh)}M{geo.fmt(x)} {geo.fmt(8-kv/2)}v{geo.fmt(kv)}',c,w)
def hexagon(kind,c,w):
    if kind=='H':return p(poly(geo.inset(HEX,.7)),c,1.4)+lettering('H',c,6.275,5.125,1.15,1.35)
    if kind=='CUH':return p(poly(geo.inset(HEX,.65)),c,1.3)+lettering('C',c,4.55,5.625,.95,1.2)+lettering('U',c,8.6,5.625,.95,1.2)
    soft=poly(geo.inset(HEX,.45));b=p(soft,c,fill=True)+p(soft,c,.9)
    if kind=='C':return b+arc_c(8.3,8,3.1,w,2.1)
    if kind=='C++':return b+arc_c(5.3,8,2.4,w,1.8)+cross(10,w)+cross(12.95,w)
    if kind=='C#':return b+arc_c(5.6,8,2.6,w,1.9)+lettering('#',w,9.35,5.5,1,1.15)
    return b+arc_c(5.6,8,2.6,w,1.9)+lettering('U',w,9.4,5.5,1,1.35)

def draw(row):
    c=COLORS[row['color']];w=COLORS['white'];ink=COLORS['ink'];sh=row['shape'];m=row['mark'];b=''
    # Main silhouettes occupy most of the 16 px square. Marks, where present,
    # occupy 6–10 px and never depend on the common paper-sheet outline.
    if '+' in sh:
        # Project files: the ecosystem mark plus a role badge, e.g. python+lock for Pipfile.lock.
        base,badge=sh.split('+');assert not m,row
        b=draw(dict(row,shape=base,mark=BADGE_BASE_MARK.get(base,'')))
        return geo.knockout(geo.transform(b,*SHRINK),BADGE_AT,BADGE_AT,TAG_GAP)+BADGES[badge](c)
    if sh=='python':
        b=p(PY_TOP,c,2.5)+p(PY_BOTTOM,COLORS['amber'],2.5)+circ(12,3.5,1.7,c)+circ(3.75,12.5,1.3,COLORS['amber'])+circ(12.4,3.1,.6,w)
        return tag(row,b) if m else b
    if sh=='notebook':
        b=rect(3,1.5,11.5,13,c,1.5,True)+p('M1.5 4h3M1.5 8h3M1.5 12h3',COLORS['amber'],1.7)
        return b+(lettering(m,c,7,5,1.1,1.4) if m else rect(6,4,5.5,2,c,.3)+p('M6 9h5.5M6 11.5h3.5',c,1.5))
    if sh=='markdown':
        # The M and the ↓ of the Markdown mark fused into one arrow, after Seti's proportions.
        # One solid colour, so nothing glows on dark sidebars; the long .markdown suffix keeps the outline.
        if row['key']=='markdown':return p('M5 1.9 8 3.9l3-2V9.1h2.1L8 14.2 2.9 9.1H5Z',c,1.4)
        b=p(poly(MD_ARROW),c,fill=True)
        return tag(row,b) if m else b
    if sh in ('word','excel','slides'):
        # Office documents: variants keep the whole composite and add the standard tag.
        if sh=='word':b=p('M6 1.5h4.5l3.5 3.5v9H6z',c,1.3)+p('M10.5 1.5V5H14M11.5 8H13M11.5 11H13',c,1.2)+rect(.5,5,9.5,9.5,c,1.5)+p('M2.1 7.3 3.1 12 5.2 9.1 7.2 12 8.2 7.3',w,1.35)
        elif sh=='excel':b=rect(5,1.5,9.5,13,c,1.3,True)+p('M6 6h8M6 10h8M10.5 2v12',c,1.2)+rect(.5,4.5,8.5,9,c,1.4)+p('M2.8 7 6.5 11M6.5 7 2.8 11',w,1.5)
        else:b=rect(1,2,14,10,c,1.3)+p('M8 12v3M5 15h6',c,1.5)+circ(8,7,3,w)+p('M8 4v3h3',c,1.3)
        return tag(row,b) if m else b
    if sh=='pdf':
        # A solid page with a translucent folded corner; variants put their letter on the page.
        b=p('M2.6 .9H10l3.4 3.4v10.8H2.6Z',c,fill=True)+f'<path d="M10 .9v3.4h3.4Z" fill="{w}" fill-opacity=".55"/>'
        return b+(lettering(m,w,6.05,5.35,1.3,1.5) if m else lettering('PDF',w,2.95,8.2,.78,1.15))
    if sh=='braces':
        # JSON: round braces left open, as in every common set; variants put their letter between them.
        return p(BRACES,c,2)+lettering(m,c,6.575,5.6,.95,1.3) if m else p(BRACES,c,2.1)
    if sh=='toml':return p('M5 2H2v12h3M11 2h3v12h-3M5.5 5.5h5M5.5 10.5h5',c,2)
    if sh=='yaml':
        b=p('M2 2.5h5M4.5 6h7M7 9.5h7M7 13h5',c,2)+circ(2,6,.8,c)+circ(4.5,9.5,.8,c)+circ(4.5,13,.8,c)
        return b if not m else p('M2 2.5h12M2 6h5M4.5 9.5h7M7 13h7',c,2)+circ(2,9.5,.8,c)+circ(4.5,13,.8,c)
    if sh=='ring':
        # R: a slate ring passes behind a bold letter, separated by a hairline gap.
        R=p('M7.4 6.6V15',c,2.3)+p('M7.4 6.6H10.6Q13 6.6 13 8.9T10.6 11.2H7.4',c,2.1)+p('M10.2 11.5 13.5 15',c,2.3)
        front=[(6.25,5.55,14.05,12.25),(6.25,5.45,8.55,16.15),(9.2,11.2,14.6,16.1)]
        b=geo.cut_strokes(p('M14.2 6.4A6.6 4.6 0 1 1 1 6.4A6.6 4.6 0 1 1 14.2 6.4',COLORS['slate'],1.8),front,.6)+R
        return tag(row,b) if m else b
    if sh=='matrix':
        # MATLAB, the matrix laboratory: brackets around a 3 × 3 matrix; .mat data adds the standard tag.
        b=p('M4.4 1.8H1.8v12.4h2.6M11.6 1.8h2.6v12.4h-2.6',c,1.8)+''.join(circ(x,y,1.05,c) for y in (4.8,8,11.2) for x in (5.2,8,10.8))
        return tag(row,b) if m else b
    if sh=='hex':b=hexagon(HEX_KIND[row['key']],c,w)
    elif sh=='seal':
        # JavaScript and TypeScript keep their letters on every module flavour; .mjs/.cjs add the standard tag.
        b=rect(1,1,14,14,c,2)
        if row['color'] in SEAL_TEXT:
            t=SEAL_TEXT[row['color']];k=1.05
            b+=lettering(t,w,(16-(3+4.5*(len(t)-1))*k)/2,5.3,k,1.25)
            return tag(row,b) if m else b
    elif sh=='punch':b=p('M3 1.5h12v13H1v-11z',c,fill=True)+p('M4 3h1M7 3h1M10 3h1',w,1)
    elif sh=='seal-outline':
        # TypeScript declarations: the seal in outline, as C headers outline the hexagon.
        t=SEAL_TEXT[row['color']];k=1.05
        b=rect(1.75,1.75,12.5,12.5,c,1.9,True)+lettering(t,c,(16-(3+4.5*(len(t)-1))*k)/2,5.3,k,1.4)
    elif sh=='orbit':
        b=p('M15 8A7 2.6 0 1 1 1 8A7 2.6 0 1 1 15 8M11.5 14.062A7 2.6 60 1 1 4.5 1.938A7 2.6 60 1 1 11.5 14.062M11.5 1.938A7 2.6 -60 1 1 4.5 14.062A7 2.6 -60 1 1 11.5 1.938',c,1.1)
        return b+(circ(8,8,1.4,c) if m=='J' else p('M8 6.2 9.8 8 8 9.8 6.2 8Z',c,fill=True))
    elif sh=='julia':return circ(8,3.7,2.8,COLORS['green'])+circ(4.3,11.3,2.8,COLORS['plum'])+circ(11.7,11.3,2.8,COLORS['rose'])
    elif sh=='gear':b=p('M6 1h4l.5 2 1 .5 2-.5 2 3-1.5 1.5v1L15 10l-2 3-2-.5-1 .5-.5 2H6l-.5-2-1-.5-2 .5-2-3L2 8.5v-1L.5 6l2-3 2 .5 1-.5z',c,fill=True)
    elif sh=='speed':b=rect(3,3,12,10,c,5)+p('M1 5h2M.5 8h2M1 11h2',c,1.5)
    elif sh=='cup':b=p('M1.9 6.6h10.6v3.2q0 3.9-5.3 3.9T1.9 9.8Z',c,fill=True)+p('M12.5 7.8h.8q1.5 0 1.5 1.55t-1.5 1.55h-.8',c,1.6)+p('M1.2 15.1h13.6',c,1.5)+p('M5.1 4.9q-1.3-1.05 0-2.1t0-2.1M8.9 4.9q-1.3-1.05 0-2.1t0-2.1',c,1.35)
    elif sh=='gem':b=p('M4 1.5h8l3 4.5-7 9-7-9Z',c,fill=True)+p('M1 6h14M4 1.5 8 15 12 1.5',w,1)
    elif sh=='oval':b=p(PHP_OVAL,c,fill=True)+p(PHP_WORD,w,1.05)
    elif sh=='moon':b=p('M11 1.5a6.7 6.7 0 1 0 3.5 11A8 8 0 0 1 11 1.5Z',c,fill=True)+circ(12.8,3.5,1.8,c)
    elif sh=='bird':b=p('M15.4 3.2 13.6 3Q11.4 3 9.8 5.4L2.2 1.4Q5.4 6 7.7 8.6Q5.6 10.2 3.7 11L.6 10.3 2.6 12.5 2.1 15.2 4.9 12.9Q10.6 12.4 13.2 7.4Q14.3 5.2 15.4 3.2Z',c,fill=True)
    elif sh=='steps':b=p('M1 3 15 1v4L1 7zm0 5 14-2v4L1 12zm0 5 14-2v3L1 16Z',c,fill=True)
    elif sh=='dart':b=p('M14.78 1.22 13.93 3.63 13.86 4.97 11.17 7.66 9.76 7.66 8.34 6.24 8.34 4.83 11.03 2.14 12.37 2.07Z',c,fill=True)+p('M9.19 6.81 4.95 11.05',c,1.8)+p('M6.22 9.78 6.29 13.53 4.81 15.01 3.82 12.18 .99 11.19 2.47 9.71Z',c,fill=True)
    elif sh=='zig':b=p('M1 1h14v3L5 12h10v3H1v-3l10-9H1Z',c,fill=True)
    elif sh=='drop':b=p('M9 1q-10 10-5 13t9-3Q12 7 9 1Z',c,fill=True)
    elif sh=='lines':b=p('M2 3h12M2 6.4h12M2 9.8h12M2 13.2h7',c,1.6)
    elif sh=='tex':b=p('M1 3.5h5.2M3.6 3.5V11M10 6.4H6.9V13H10M6.9 9.7h2.5M10.6 3.5 15 11M15 3.5 10.6 11',c,1.6)
    elif sh=='shield':b=p('M1.5 1.5h13l-1.5 11L8 15l-5-2.5z',c,fill=True)
    # HTML: the shield most sets draw, carrying the <> the others draw; SECURITY.md keeps the plain green shield.
    elif sh=='crest':b=p(poly(CREST),c,fill=True)+p(poly(CREST),c,.9)+p('M6.5 4.6 3.9 7.75 6.5 10.9M9.5 4.6 12.1 7.75 9.5 10.9',w,1.6)
    elif sh=='hash':b=p('M6.2 1.8 4.6 14.2M11.6 1.8 10 14.2M2 5.6h12.4M1.6 10.4h12.4',c,1.9)
    elif sh=='chevron':b=p('M1 2h4l3 6 3-6h4L8 15Z',c,fill=True)
    elif sh=='ribbon':b=p('M12 2q-2-2-5 0L3 5q-3 4 2 5l6-5q4-1 2 4l-6 5q-3 2-5-1',c,3)
    elif sh=='rocket':b=p('M6 1h4l5 11-5-2-2-6-2 6-5 2Z',c,fill=True)+p('M6 12 8 15l2-3',COLORS['clay'],2)
    elif sh=='sliders':b=p('M2 3h12M2 8h12M2 13h12',c,1.5)+rect(4,1,2.5,4,c,1)+rect(10,6,2.5,4,c,1)+rect(5,11,2.5,4,c,1)
    elif sh=='angle':b=p('M5 3 1 8l4 5M11 3l4 5-4 5M9.5 2 6.5 14',c,1.7)
    elif sh=='key':b=p('M7.2 5.4a3.4 3.4 0 1 0 6.8 0a3.4 3.4 0 1 0-6.8 0',c,2.1)+p('M8.2 7.8 2 14M3.6 12.4 5 13.8M5.6 10.4 7 11.8',c,2.1)
    elif sh=='lock':b=p('M4.5 7V5a3.5 3.5 0 0 1 7 0v2',c,1.8)+rect(2,6.5,12,8.5,c,2)
    elif sh=='tune':b=rect(1.75,1.75,12.5,12.5,c,3,True)+p('M5.5 4.6V11.4M10.5 4.6V11.4',c,1.3)+circ(5.5,9.3,1.8,c)+circ(10.5,6.7,1.8,c)
    # Git: the no-entry diamond for ignore lists, the branch for the other Git files.
    elif sh=='git':b=p(GIT,c,fill=True)+circ(8,8,3.1,w,True).replace('"1.5"','"1.4"')+p('M5.9 10.1 10.1 5.9',w,1.4)
    elif sh=='git-branch':b=p(GIT,c,fill=True)+p('M4.9 4.9 7.1 7.1V11M7.1 7.1 9.9 9.9',w,1.3)+circ(7.1,7.1,1.15,w)+circ(7.1,11.3,1.25,w)+circ(10.25,10.25,1.25,w)
    elif sh=='terminal':b=rect(1,2,14,12,c,1.5,True)+p('M3 5 6 8 3 11M8 11h4',c,1.6)
    elif sh=='slant':b=p('M3.2 2.5h11.6l-2.4 11H.8Z',c,1.5)+p('M4.6 5.6 7.4 8 4 10.4M8.4 10.6h3',c,1.6)
    elif sh=='nib':b=p('M2.32 13.68 3.66 7.39 6.77 4.28 11.72 9.23 8.61 12.34Z',c,fill=True)+p('M7.91 3.71 10.73 .88 15.12 5.27 12.29 8.09Z',c,fill=True)+p('M2.74 13.26 6.7 9.3',w,1.1)+circ(7.27,8.73,1.05,w)
    elif sh=='image':b=photo(c)
    elif sh=='video':b=rect(1,3,11,10,c,2)+p('M12 6 15 4v8l-3-2z',c,fill=True)+p('M5 5.5 9 8l-4 2.5Z',w,fill=True)
    elif sh=='audio':b=p('M1 6v4M4 3v10M7 1v14M10 4v8M13 6v4',c,1.8)
    elif sh=='zip':b=p('M2 2h12v13H2ZM1 2h14V.5H1Z',c,fill=True)+p('M7 2h2v2H7v2h2v2H7v2h2',w,1.3)+rect(6.5,10,3,3,w,.8,True)
    elif sh=='database':b=p('M1.5 4q6.5-5 13 0v8q-6.5 5-13 0ZM1.5 4q6.5 5 13 0M1.5 8q6.5 5 13 0',c,1.7)
    elif sh=='grid':b=rect(1.5,1.5,13,13,c,1,True)+p('M2 5h12M6 5v9M10 5v9M2 10h12',c,1.3)+rect(2,2,12,2,c)
    elif sh=='cube':b=p('M8 1 15 5v7l-7 3-7-3V5ZM1 5l7 3 7-3M8 8v7',c,1.5)
    elif sh=='hammer':b=p(HAMMER,c,fill=True)
    elif sh=='chip':
        # Compiled Python: a chip carrying the two snakes in white.
        snakes=p(PY_TOP,w,2.5)+p(PY_BOTTOM,w,2.5)+circ(12,3.5,1.7,w)+circ(3.75,12.5,1.3,w)
        b=(rect(2.6,2.6,10.8,10.8,c,1.8)+p('M6 .8v1.8M10 .8v1.8M6 13.4v1.8M10 13.4v1.8M.8 6h1.8M.8 10h1.8M13.4 6h1.8M13.4 10h1.8',c,1.4)
           +geo.transform(snakes,.5,.5,3.95,4.05,.55))
    elif sh=='diff':b=rect(2,1.5,12,13,c,1.3,True)+p('M4.5 5h7M8 2.5v5M4.5 11h7',c,1.7)
    elif sh=='ship':b=p('M.8 9.4h14.4l-2 4q-.4.8-1.3.8H4.1q-.9 0-1.3-.8Z',c,fill=True)+rect(2,6.1,3.6,2.5,c,.4)+rect(6.2,6.1,3.6,2.5,c,.4)+rect(10.4,6.1,3.6,2.5,c,.4)+rect(6.2,2.8,3.6,2.5,c,.4)
    elif sh=='mesh':b=p('M8 1.2 1 12.2 8.8 15Z',c,fill=True)+f'<path d="M8 1.2 8.8 15 15 12.2Z" fill="{c}" fill-opacity=".55"/>'
    elif sh=='blender':
        b=(p('M9.6 4.1 5.6 1.4M5.6 7.6H1.6M5.9 11.2 1.8 14.4',c,2.1)
           +p('M15.2 9.8A5.6 5.6 0 1 1 4 9.8A5.6 5.6 0 1 1 15.2 9.8ZM12.4 9.8A2.8 2.8 0 1 0 6.8 9.8A2.8 2.8 0 1 0 12.4 9.8Z',c,fill=True)
           +circ(9.6,9.8,1.75,COLORS['blue']))
    elif sh=='book':b=p('M8 4Q5 1 1 2v11q4-1 7 2 3-3 7-2V2q-4-1-7 2Zm0 0v11',c,1.5)
    elif sh=='scales':b=p('M8 1v13M4 15h8M2 4h12M3 4 1 9h5L3 4M13 4l-3 5h5Z',c,1.5)
    elif sh=='history':b=p('M3 4a6 6 0 1 1-1 7M1 1v4h4M8 4v4l3 2',c,1.7)
    elif sh=='package':b=p('M1 4 8 1l7 3v8l-7 3-7-3Zm0 0 7 3 7-3M8 7v8M4.5 2.5l7 3v3',c,1.5)
    elif sh=='robot':
        b=(p('M8 4.6V2.6',c,1.3)+circ(8,2,1.1,c)+rect(1.9,4.4,12.2,10.4,c,2.6)+rect(.4,7.8,1.8,3.6,c,.6)+rect(13.8,7.8,1.8,3.6,c,.6)
           +circ(5.6,8.7,1.35,w)+circ(10.4,8.7,1.35,w)+p('M5.9 11.8h4.2',w,1.2))
    # Tooling splits by purpose: tool configs, lint/format rules and pinned runtime versions.
    elif sh=='wrench':b=p('M13.95 3.82A4.1 4.1 0 1 1 12.18 2.06L9.56 4.67 11.32 6.44Z',c,fill=True)+p('M8.6 7.4 3.09 12.91',c,2.6)
    elif sh=='broom':b=p('M12.77 2.23 8.81 6.19',c,1.7)+p('M7.61 4.98 10.02 7.39 9.1 8.31 6.69 5.9Z',c,fill=True)+p('M6.13 6.19 8.81 8.87 5.42 14.53 .47 9.58Z',c,fill=True)+p('M6.45 7.63 2.56 10.68M7.37 8.55 4.32 12.44',w,.75)
    elif sh=='pin':b=p('M11.14 .63 15.17 4.66 14.13 5.7 13.35 4.92 10.75 7.53 10.55 10.71 9.77 11.49 4.31 6.03 5.09 5.25 8.28 5.05 10.88 2.45 10.1 1.67Z',c,fill=True)+p('M7.04 8.76 3.66 12.14',c,1.4)
    elif sh=='font':b=p('M1.6 14 6.6 1.6M4 9.6h5.6M.5 14.3h2.4M10 14.3h3.4',c,1.35)+p('M6.6 1.6 11.6 14',c,2.6)
    elif sh=='loop':b=p('M8 4.8C10 1.5 14.7 1.5 14.7 4.8S10 8.1 8 4.8S1.3 1.5 1.3 4.8S6 8.1 8 4.8Z',c,2.2)
    elif sh=='rosette':
        tails=p('M4.6 9.6 7 10.6 5.6 15.3 4.4 14 3 14.8ZM11.4 9.6 13 14.8 11.6 14 10.4 15.3 9 10.6Z',c,fill=True)
        seal=p('M6.83 2.05Q8 .5 9.16 2.05Q10.95 1.29 11.18 3.22Q13.11 3.45 12.35 5.24Q13.9 6.4 12.35 7.57Q13.11 9.35 11.18 9.58Q10.95 11.51 9.16 10.75Q8 12.3 6.83 10.75Q5.05 11.51 4.82 9.58Q2.89 9.35 3.65 7.57Q2.1 6.4 3.65 5.24Q2.89 3.45 4.82 3.22Q5.05 1.29 6.83 2.05Z',c,fill=True)
        b=tails+seal+circ(8,6.4,2.2,w,True).replace('"1.5"','"1.1"')
    elif sh=='sphere':b=circ(7.6,7.6,6.4,c)+f'<circle cx="6" cy="6" r="3.9" fill="{w}" fill-opacity=".28"/><circle cx="5.3" cy="5.3" r="1.7" fill="{w}" fill-opacity=".8"/>'
    # Language motifs. Perl takes the onion so that the camel can stay with OCaml.
    elif sh=='onion':b=p('M8 1.2C9 3.6 14.6 5.4 14.6 9.8 14.6 13.3 11.6 15 8 15S1.4 13.3 1.4 9.8C1.4 5.4 7 3.6 8 1.2Z',c,fill=True)+p('M8 4.9C5.6 7.6 5.4 11.6 6.5 14.3M8 4.9C10.4 7.6 10.6 11.6 9.5 14.3',w,1.05)
    elif sh=='e-loop':b=p('M2.3 8.3H13.7A5.7 5.3 0 1 0 12.3 11.9',c,2.2)
    elif sh=='star':b=p(poly(STAR),c,fill=True)+p(poly(STAR),c,1.1)
    elif sh=='crown':b=p(CROWN,c,fill=True)+p(CROWN,c,1)+rect(1.9,13.6,12.2,1.8,c,.7)+circ(1.4,4.4,1.25,c)+circ(8,2.2,1.35,c)+circ(14.6,4.4,1.25,c)
    # V: two crossing arms, the back one translucent like a fold, so it never reads as Vue's solid V.
    elif sh=='fold-v':b=tint([(15.2,1.6),(11.1,1.6),(6.1,14.4),(10.2,14.4)],c)+p(poly([(.8,1.6),(4.9,1.6),(9.9,14.4),(5.8,14.4)]),c,fill=True)
    elif sh=='d-moon':b=p('M2.7 2.9v10.2h3.5q5.6 0 5.6-5.1T6.2 2.9Z',c,2.2)+circ(13.9,2.4,1.55,c)
    elif sh=='italic-p':b=p('M3.3 14.7 5.6 1.7h4.3q4.3 0 3.7 3.7t-5 3.7H4.6',c,2.3)
    elif sh=='window':b=rect(1,1.8,14,12.8,c,1.6,True)+rect(1,1.8,14,3.1,c,1.2)+lettering('VB',c,4.25,7.4,1,1.5)
    elif sh=='facets':b=''.join(tint(t,c,a) if a else p(poly(t),c,fill=True) for t,a in FACETS)
    elif sh=='arrows':b=p('M8 3v10M3 8h10',c,1.9)+''.join(p(poly(h),c,fill=True) for h in ARROW_HEADS)
    elif sh=='camel':b=p('M.9 4.8 2.3 3h1.6q.7.6.8 2.2t1.2 2.2q1.1 0 1.7-2.2Q8.6 2.6 10 4.6t2.6 2.4q2 .4 2.3 2v1.6H4.4q-1-.2-1.2-1.8L2.6 6H1.4Z',c,fill=True)+p('M5.2 10v5.1M7.3 10v5.1M12 10v5.1M14.1 10v5.1',c,1.35)
    # F#: two chevrons close around a small diamond; the right chevron is one step lighter.
    elif sh=='diamond':b=p(poly([(.6,8),(7.2,1.1),(7.2,4.6),(3.8,8),(7.2,11.4),(7.2,14.9)]),c,fill=True)+tint([(15.4,8),(8.8,1.1),(8.8,4.6),(12.2,8),(8.8,11.4),(8.8,14.9)],c)+p(poly([(8,5.7),(10.3,8),(8,10.3),(5.7,8)]),c,fill=True)
    # Assembly: an outlined DIP package with its pin-1 notch; compiled binaries keep the solid chip.
    elif sh=='dip':b=p('M3 3.4h3.6a1.4 1.4 0 0 0 2.8 0H13q1.3 0 1.3 1.3v6.6q0 1.3-1.3 1.3H3q-1.3 0-1.3-1.3V4.7Q1.7 3.4 3 3.4Z',c,1.4)+p('M4.2 1.1v1.5M11.8 1.1v1.5M4.2 13.4v1.5M8 13.4v1.5M11.8 13.4v1.5',c,1.3)+rect(5.6,6.6,4.8,3.4,c,.6)
    # Agent instruction files: Claude's spark, Gemini's four-point star, Copilot's goggles, Cursor's cut cube.
    elif sh=='spark':b=p(''.join(seg(pol(8,8,.6,a),pol(8,8,r,a)) for a,r in SPARK),c,1.4)
    elif sh=='sparkle':b=p('M8 .7'+''.join(f'A8.6 8.6 0 0 0 {x} {y}' for x,y in ((15.3,8),(8,15.3),(.7,8),(8,.7)))+'Z',c,fill=True)
    elif sh=='goggles':b=p('M3.7 2.4H5.3Q7.4 2.4 7.4 4.5V4.9Q7.4 7 5.3 7H3.7Q1.6 7 1.6 4.9V4.5Q1.6 2.4 3.7 2.4ZM10.7 2.4H12.3Q14.4 2.4 14.4 4.5V4.9Q14.4 7 12.3 7H10.7Q8.6 7 8.6 4.9V4.5Q8.6 2.4 10.7 2.4Z',c,1.35)+p('M2.3 8.5v2.3q0 2.9 5.7 2.9t5.7-2.9V8.5',c,1.35)+p('M6.3 9.9v1.5M9.7 9.9v1.5',c,1.55)
    elif sh=='cut-cube':b=tint([(1.9,4.9),(8,1.1),(14.1,4.9)],c)+p(poly([(1.9,5.9),(7.5,8.8),(7.5,15),(1.9,12)]),c,fill=True)+tint([(8.5,15),(14.1,5.9),(14.1,12)],c,.8)
    # Well-known tools keep the motif their icons share; Prettier and CMake keep several colours.
    elif sh=='bolt':b=p(poly(BOLT),c,fill=True)+p(poly(BOLT),c,.8)
    elif sh=='n-ring':b=circ(8,8,6.6,c,True).replace('"1.5"','"1.4"')+p('M5.4 11V5.2l6.4 8.2M10.6 5.2v3.7',c,1.5)
    elif sh=='hex-ring':b=p(poly([pol(8,8,6.8,60*k-90) for k in range(6)]),c,1.6)+p(poly([pol(8,8,2.9,60*k-90) for k in range(6)]),c,fill=True)
    elif sh=='bars':b=''.join(p(f'M{x0} {y}H{x1}',COLORS[k],1.7) for y,x0,x1,k in PRETTIER)
    elif sh=='delta':b=''.join(p(poly(geo.inset(t,.3)),COLORS[k],fill=True) for t,k in CMAKE)
    elif sh=='leaf':b=tint(LEAF[0],c)+tint(LEAF[1],c)+p(poly(LEAF[2]),c,fill=True)
    elif sh=='elephant':b=p('M1.4 14.8V9.6Q1.4 5.6 5.4 5.6H9.6Q10 3.2 12.4 3.2Q15.1 3.2 15.1 6V12.6Q15.1 13.4 14.2 13.4H13.6V9L12.4 9.6V14.8H10.6V11.8H8.2V14.8H6.4V11.8H3.4V14.8Z',c,fill=True)
    elif sh=='wedge':b=p(poly(KOTLIN),c,fill=True)+p(poly(KOTLIN),c,.9)
    elif sh=='bind':b=''.join(tint(t,c,a) if a else p(poly(t),c,fill=True) for t,a in HASKELL)
    elif sh=='snowflake':
        # Nix: six λ arms around a hexagonal hole, alternate arms one step lighter.
        for k in range(6):
            a=60*k-60;u=(math.cos(math.radians(a)),math.sin(math.radians(a)))
            at=lambda t:(8+t*u[0]-1.45*u[1],8+t*u[1]+1.45*u[0])
            d=seg(at(-2.5),at(6.6))+seg(at(2.6),pol(*at(2.6),2.6,a+60))
            b+=p(d,c,1.55) if k%2==0 else f'<path d="{d}" stroke="{c}" stroke-width="1.55" stroke-opacity=".55"/>'
    elif sh=='blocks':b=''.join(p(poly(t),c,fill=True) for t in ([(.8,1),(5,3.1),(5,7.5),(.8,5.4)],[(5.8,3.5),(10,5.6),(10,10),(5.8,7.9)],[(5.8,8.7),(10,10.8),(10,15.2),(5.8,13.1)]))+tint([(10.8,5.6),(15,3.5),(15,7.9),(10.8,10)],c)
    elif sh=='graph':
        v=[pol(8,8,6.3,60*k-90) for k in range(6)]
        b=p(poly(v),c,1.05)+p(poly(v[::2]),c,1.05)+''.join(circ(geo.fmt(x),geo.fmt(y),1.3,c) for x,y in v)
    elif sh=='prism':b=p(poly(PRISM)+poly(PRISM_FACE[::-1]),c,fill=True)+p(poly(PRISM),c,.9)+tint(PRISM_FACE,c,.45)
    elif sh=='notch':b=p('M1.8 1H5.2A2.8 2.8 0 0 0 10.8 1H14.2Q15 1 15 1.8V14.2Q15 15 14.2 15H1.8Q1 15 1 14.2V1.8Q1 1 1.8 1Z',c,fill=True)+lettering('WA',w,4.25,7.6,1,1.35)
    elif sh=='quadrants':b=p('M7.45 7.45V1.223A6.8 6.8 0 0 0 1.223 7.45ZM8.55 7.45H14.777A6.8 6.8 0 0 0 8.55 1.223ZM8.55 8.55V14.777A6.8 6.8 0 0 0 14.777 8.55ZM7.45 8.55H1.223A6.8 6.8 0 0 0 7.45 14.777Z',c,fill=True)
    elif sh=='feed':b=circ(3.4,12.6,1.7,c)+p('M3 7.7A5.3 5.3 0 0 1 8.3 13M3 3.4A9.6 9.6 0 0 1 12.6 13',c,1.9)
    # Web neighbours: Sass's looped S, PostCSS's circle-triangle-circle and the template engines' motifs.
    elif sh=='swirl':b=p('M13.2 4.4C12.3 1.7 6.6 1.6 5.2 4.3C3.9 6.8 11.7 7.1 11.7 10.5C11.7 13.7 6.3 15.3 3.7 13.4C2.2 12.2 3.4 10.2 6.3 10.9',c,2.1)
    elif sh=='alchemy':b=circ(8,8,6.7,c,True).replace('"1.5"','"1.25"')+p(poly([pol(8,8,6.7,a) for a in (-90,30,150)]),c,1.25)+circ(8,8,3.35,c,True).replace('"1.5"','"1.25"')
    elif sh=='mustache':b=''.join(p(d,c,fill=True) for d in MUSTACHE)
    elif sh=='torii':
        leg=[(4,4.3),(5.7,4.3),(5.3,15),(3.4,15)]
        b=(p('M.6 1.3Q8 3.3 15.4 1.3L15.1 3.7Q8 5.4 .9 3.7Z',c,fill=True)+rect(1.8,6.3,12.4,1.6,c,.3)+p(poly(leg),c,fill=True)
           +p(poly([(16-x,y) for x,y in leg]),c,fill=True)+rect(7.2,4.4,1.6,2,c))
    elif sh=='sprout':b=p('M8.2 15.1C8.2 12.4 7.9 10.4 8.5 7.6',c,1.7)+p('M8.2 10.3C5.3 10.8 2.4 8.9 1.6 5.2C5.1 4.9 7.7 6.6 8.2 10.3Z',c,fill=True)+p('M8.6 7.9C8.1 4.6 10.4 1.6 14.5 1.2C14.8 5.1 12.3 7.8 8.6 7.9Z',c,fill=True)
    elif sh=='pug':b=p(PUG,c,fill=True)+p(PUG_EARS,c,fill=True)+p('M5.4 11.6Q6.8 13.1 8 11.6Q9.2 13.1 10.6 11.6',w,1.1)+p('M6.9 9.6h2.2L8 10.8Z',w,fill=True)
    elif sh=='waves':b=p(''.join(f'M1.6 {y}q1.6-1.8 3.2 0t3.2 0 3.2 0 3.2 0' for y in (4,8.1,12.2)),c,1.7)
    elif sh=='percent':b=p('M5.6 3.6 1.4 8l4.2 4.4',c,2)+circ(8.9,4.7,1.5,c)+circ(13.4,11.3,1.5,c)+p('M14.2 3.4 8.1 12.6',c,1.7)
    # Image formats: a checkerboard sky for PNG, a play corner for GIF, block pixels for BMP, the favicon
    # star for ICO, a page behind the picture for TIFF and three layers for PSD.
    elif sh=='checker':
        k=12.5/4
        b=(rect(1,1,14,14,c,1.5,True)+''.join(f'<rect x="{geo.fmt(1.75+i*k)}" y="{geo.fmt(1.75+j*k)}" width="{geo.fmt(k)}" height="{geo.fmt(k)}" fill="{c}" fill-opacity=".45"/>' for i in range(4) for j in range(2) if (i+j)%2==0)
           +p('M1.75 13.6 6 7.6 9 10.6l2-2 3.25 5Z',c,fill=True))
    elif sh=='image-play':
        play=poly([(10.2,9.4),(15.3,12.55),(10.2,15.7)])
        b=geo.knockout(geo.transform(photo(c),*SHRINK),9.2,8.6,TAG_GAP)+p(play,c,fill=True)+p(play,c,.9)
    elif sh=='pixels':b=rect(1,1.5,14,13,c,1.5,True)+''.join(rect(geo.fmt(2.3+i*2.95),geo.fmt(11.6-r*2.95),2.5,2.5,c,.35) for r,cols in ((0,range(4)),(1,(1,2)),(2,(1,))) for i in cols)+rect(10.7,3.4,2.4,2.4,c,.35)
    elif sh=='favicon':b=rect(1.75,1.75,12.5,12.5,c,2.5,True)+p(poly(FAVICON_STAR),c,fill=True)+p(poly(FAVICON_STAR),c,.8)
    elif sh=='stack':
        b=(p('M4 3.3V2.8Q4 1.2 5.6 1.2H13.4Q15 1.2 15 2.8V9.6Q15 11.2 13.4 11.2H13',c,1.4)+rect(1,4.4,11,10.4,c,1.4,True).replace('"1.5"','"1.4"')
           +p('M1.9 12.9 5 9.3 7.4 11.6 8.8 10.2 11.1 12.9Z',c,fill=True)+circ(9.1,7,1.2,c))
    elif sh=='layers':
        top=poly([(8,1.2),(15,5),(8,8.8),(1,5)])
        b=p(top,c,fill=True)+p(top,c,.9)+p('M1.2 8.4 8 12.1 14.8 8.4M1.2 11.6 8 15.3 14.8 11.6',c,1.5)
    # Tests: one lab vessel per language; Gherkin keeps Cucumber's seeded speech bubble.
    elif sh=='flask':b=p('M6.5 1.4V5.7L2.1 12.5Q1.2 14.5 3.4 14.5H12.6Q14.8 14.5 13.9 12.5L9.5 5.7V1.4M5.2 1.4H10.8',c,1.5)+p('M4.3 9.1H11.7L13.9 12.5Q14.8 14.5 12.6 14.5H3.4Q1.2 14.5 2.1 12.5Z',c,fill=True)
    elif sh=='round-flask':b=p('M6.5 1.4V5.4A4.6 4.6 0 1 0 9.5 5.4V1.4M5.2 1.4H10.8',c,1.5)+p('M3.4 9.9H12.6A4.6 4.6 0 0 1 3.4 9.9Z',c,fill=True)
    elif sh=='tube':b=p('M5.6 1.4V11.9A2.4 2.4 0 0 0 10.4 11.9V1.4M4.3 1.4H11.7',c,1.5)+p('M5.6 7.6H10.4V11.9A2.4 2.4 0 0 1 5.6 11.9Z',COLORS['amber'],fill=True)
    elif sh=='cucumber':b=p('M8.3 1.2A6.4 6.4 0 1 1 5.2 13.2L1.3 14.8 2.4 11A6.4 6.4 0 0 1 8.3 1.2Z',c,fill=True)+''.join(circ(geo.fmt(8.3+3.1*math.cos(math.radians(a))),geo.fmt(7.6+3.1*math.sin(math.radians(a))),.95,w) for a in range(-90,270,60))
    # Community files and logs.
    elif sh=='quotes':b=p(quote(-.6),c,fill=True)+p(quote(7),c,fill=True)
    elif sh=='heart':b=p(HEART,c,fill=True)
    elif sh=='people':b=circ(5.7,5.1,2.8,c)+p('M.8 15C.8 11.7 3 9.3 5.7 9.3S10.6 11.7 10.6 15Z',c,fill=True)+circ(11.6,4.1,2.4,c)+p('M11.4 15H15.2V13.6C15.2 10.5 13.6 8.5 11.6 8.5C10.9 8.5 10.3 8.7 9.8 9.1C10.9 10.5 11.4 12.6 11.4 15Z',c,fill=True)
    elif sh=='user-plus':b=person(c)+p('M12.9 3.2v4M10.9 5.2h4',c,1.8)
    elif sh=='user-check':b=person(c)+p('M10.4 5.4 12.2 7.2 15.2 3.8',c,1.8)
    elif sh=='log':b=p('M1.6 2.4h12.8M1.6 5.6h12.8M1.6 9h4.4M1.6 12.4h4.4',c,1.6)+circ(11.7,11.6,3.3,c,True)+p('M11.7 9.9v1.8l1.2.9',c,1.2)
    # Science data.
    elif sh=='globe':b=circ(8,8,6.6,c,True)+p('M1.6 8h12.8M8 1.4C4.6 4.4 4.6 11.6 8 14.6C11.4 11.6 11.4 4.4 8 1.4M2.4 4.8h11.2M2.4 11.2h11.2',c,1.2)
    elif sh=='hierarchy':b=rect(5.3,1.2,5.4,4.2,c,1)+p('M8 5.4v2.4M3.7 10.4V7.8h8.6v2.6',c,1.5)+rect(1.2,10.4,5,4.4,c,1)+rect(9.8,10.4,5,4.4,c,1)
    elif sh=='jar':b=rect(4,1,8,2.8,c,.9)+p('M4.4 4.7Q2.3 5.8 2.3 8.6V12.6Q2.3 14.8 4.5 14.8H11.5Q13.7 14.8 13.7 12.6V8.6Q13.7 5.8 11.6 4.7',c,1.5)+p('M6.2 12.3 9.9 7.7',c,2.7)
    elif sh=='telescope':b=p(poly(TELESCOPE),c,fill=True)+p(poly(TELESCOPE),c,.8)+p('M7.9 8.9 4.6 14.8M7.9 8.9 11.2 14.8',c,1.5)
    elif sh=='boxes':
        for cx,cy in ((8,4.4),(4.6,10.9),(11.4,10.9)):
            r=3.6;y0,x1,x2=cy-r/2,cx-.866*r,cx+.866*r
            b+=(p(poly([(cx,cy-r),(x2,y0),(x2,cy+r/2),(cx,cy+r),(x1,cy+r/2),(x1,y0)]),c,fill=True)
                +p(f'M{geo.fmt(cx)} {geo.fmt(cy)}V{geo.fmt(cy+r)}M{geo.fmt(cx)} {geo.fmt(cy)}L{geo.fmt(x1)} {geo.fmt(y0)}M{geo.fmt(cx)} {geo.fmt(cy)}L{geo.fmt(x2)} {geo.fmt(y0)}',w,.85))
    elif sh=='cells':b=rect(1,1,14,14,c,2.5)+''.join(rect(geo.fmt(2.6+i*(3.1+.75)),geo.fmt(2.6+j*(3.1+.75)),3.1,3.1,w,.5) for i,j in ((1,0),(2,0),(0,1),(1,1),(2,1),(0,2),(1,2)))
    elif sh=='shelf':b=p('M2.6 3.4v9.6M6.2 1.8v11.2M9.6 4.6v8.4',c,2.4)+p(poly(LEANING_BOOK),c,fill=True)+p(poly(LEANING_BOOK),c,.7)+p('M.9 14.8H15.1',c,1.4)
    # Languages and tools.
    elif sh=='clojure':b=p('M3.1 12.9A6.93 6.93 0 0 1 12.9 3.1Z',c,fill=True)+p('M12.9 3.1A6.93 6.93 0 0 1 3.1 12.9Z',COLORS['blue'],fill=True)+p('M5.3 4.6Q6.9 4.4 7.7 6.4L10.8 12.1M8.4 8.2 5.6 12.1',w,1.6)
    elif sh=='lambda':b=p('M2.6 1.8H4.4Q5.9 1.8 6.6 3.5L11.3 14.2H13.4M7.7 6.3 3.1 14.2',c,2.1)
    elif sh=='fox':b=p(poly(FOX),c,fill=True)+p(poly(FOX),c,.8)
    elif sh=='chevrons':b=''.join(p(poly(h),c,fill=True)+p(poly(h),c,.8) for h in (PROTO,[(16-x,y) for x,y in PROTO]))
    elif sh=='app':b=rect(1,1.8,14,12.4,c,1.8,True)+rect(1,1.8,14,3.4,c,1.2)+p('M6.6 7.7v4.6l4-2.3Z',c,fill=True)
    elif sh=='cog':b=cog(c)
    elif sh=='binary':b=lettering('10',c,3.875,1.4,1.1,1.5)+lettering('01',c,3.875,9.1,1.1,1.5)
    # Package managers with pictures of their own: Yarn's cat, pnpm's tiles, Bun, Deno, Poetry's fan, uv's squared U.
    elif sh=='cat':b=p(CAT,c,fill=True)+p('M5.4 14.6C3 14.8 1.3 14 1.3 12.1',c,1.5)+circ(11.3,4.5,.62,w)
    elif sh=='tiles':b=''.join(rect(geo.fmt(1+i*4.9),geo.fmt(1+j*4.9),4.2,4.2,c if n<4 else ink,.7) for n,(i,j) in enumerate(((0,0),(1,0),(2,0),(2,1),(1,1),(0,2),(1,2),(2,2))))
    elif sh=='bun':b=p('M8 2C11.9 3 15 5.5 15 9.3C15 12.7 12 14.6 8 14.6S1 12.7 1 9.3C1 5.5 4.1 3 8 2Z',c,fill=True)+circ(5.3,9.1,.95,w)+circ(10.7,9.1,.95,w)+p('M6.7 11.1Q8 12.4 9.3 11.1',w,1.1)
    elif sh=='deno':b=circ(8,8,7,c)+p(DINO,w,fill=True)+circ(9.7,4.9,.62,c)
    elif sh=='poetry':
        b=(p('M2.4 1.2V11.6A9.4 9.4 0 0 0 9.9 8.3Z',c,fill=True)+tint([(2.9,1.2),(10.45,7.9),(12.4,4.4),(13.6,1.2)],c)
           +p('M10.4 9.1A10.6 10.6 0 0 1 3 12.6L5.3 15.1A13.2 13.2 0 0 0 12.4 10.6Z',c,fill=True))
    elif sh=='uv':b=p('M1.4 1.4H7.1V10.2H8.9V1.4H14.6V14.6H13V13.3H11.9Q11.4 14.6 10 14.6H3.4Q1.4 14.6 1.4 12.6Z',c,fill=True)
    # Build systems: Visual Studio's ribbon, Maven's feather, Meson's seeded triangle, Ninja's masked head.
    elif sh=='vs':b=p(poly(VS)+''.join(poly(h) for h in VS_HOLES),c,fill=True)
    elif sh=='feather':b=p('M14.9 1.1C10.5 1.4 6.4 4.2 4.6 9.4L4.1 11.9 6.6 11.4C11.4 10.4 14.4 6.2 14.9 1.1Z',c,fill=True)+p('M1.4 14.6 11.2 4.8',c,1.3)+p('M5.4 10.6 11.6 4.4M7.6 4.9 8.6 6.9M10.7 2.6 11.3 4.4',w,.9)
    elif sh=='meson':b=p('M8 1.2C11.4 3.2 14.6 7.6 14.8 13.4C10.6 15.6 5.4 15.6 1.2 13.4C1.4 7.6 4.6 3.2 8 1.2Z',c,fill=True)+p('M10.6 8.6C10.4 10.4 9.2 11.8 8 12.6C6.8 11.8 5.6 10.4 5.4 8.6C6.6 7.6 9.4 7.6 10.6 8.6Z',w,fill=True)
    elif sh=='ninja':b=circ(7.4,8.6,6.3,c)+rect(1.8,6.4,11.2,3.2,w,1.6)+circ(5.2,8,.85,c)+circ(9.6,8,.85,c)+p('M13.3 5.9 15.3 4.2M13.5 8.1 15.5 8.7',c,1.3)
    # Specialised formats: an e-reader, piano keys, woven parquet, Figma's pieces, Org's unicorn.
    elif sh=='ereader':b=rect(2.4,.9,11.2,14.2,c,2.2)+rect(4,2.6,8,8.8,w,.6)+p('M5.5 4.7h5M5.5 6.9h5M5.5 9.1h3.2',c,1.1)+circ(8,13.2,.85,w)
    elif sh=='piano':b=rect(1,1.8,14,12.4,c,1.8,True)+p('M4.5 8.8V13.4M8 8.8V13.4M11.5 8.8V13.4',c,1.2)+rect(3.3,2.4,2.4,6.6,c,.45)+rect(6.8,2.4,2.4,6.6,c,.45)
    elif sh=='parquet':
        q,g,gp=6.6,.8,.5;t=(q-2*gp)/3
        for i,j in ((0,0),(1,0),(0,1),(1,1)):
            x=1+i*(q+g);y=1+j*(q+g)
            for k in range(3):
                o=k*(t+gp);b+=rect(geo.fmt(x+o),geo.fmt(y),geo.fmt(t),q,c,.35) if (i+j)%2==0 else rect(geo.fmt(x),geo.fmt(y+o),q,geo.fmt(t),c,.35)
    elif sh=='figma':b=''.join(p(d,COLORS[k],fill=True) for d,k in FIGMA)+circ(10.2,8,2.2,COLORS['cyan'])+p('M8 10.2H5.8A2.2 2.2 0 1 0 8 12.4Z',COLORS['green'],fill=True)
    elif sh=='unicorn':b=p(UNICORN,c,fill=True)+p(poly([(8.6,4.9),(5.6,.6),(10.1,4.3)]),c,fill=True)+circ(7.7,7,.62,w)
    else:raise ValueError(sh)
    if m:
        if sh in TAGGED:return tag(row,b)
        # Fortran's punch card and the Rust and Go marks carry their letters in white at the centre.
        one=len(m)==1;scale=1.35 if one else 1.05
        b+=lettering(m,w,(16-(3+4.5*(len(m)-1))*scale)/2,5.3,scale,1.4 if one else 1.25)
    return b

def build(root=ROOT):
    dest=root/'icons/files';dest.mkdir(parents=True,exist_ok=True)
    mapping={'schemaVersion':1,'icons':{'file':'icons/file.svg','folder':'icons/folder.svg','folder-open':'icons/folder-open.svg'},'fileNames':{},'fileExtensions':{},'folderNames':{},'folderNamesExpanded':{}}
    catalogue=[];seen=set();bodies={}
    for row in ROWS:
        assert (row['kind'],row['key']) not in seen,row;seen.add((row['kind'],row['key']))
        # Preserve a stable filename across future edits and avoid name/extension collisions.
        slug=('dot-' if row['key'].startswith('.') else '')+re.sub('[^a-z0-9]+','-',row['key']).strip('-')
        asset=f"icons/files/{row['kind']}-{slug}.svg"
        body=draw(row)
        if body in bodies:raise AssertionError(f"Indistinguishable geometry: {row['key']} and {bodies[body]}")
        bodies[body]=row['key'];(root/asset).write_text(svg(body),encoding='utf-8',newline='\n')
        mapping['fileNames' if row['kind']=='name' else 'fileExtensions'][row['key']]=asset
        catalogue.append({**row,'path':asset})
    assert len({r['path'] for r in catalogue})==len(catalogue)
    marks={('' if r['kind']=='name' else '*.')+r['key']:r['path'] for r in catalogue}
    shared=[(target,keys.split()) for target,keys in ALIASES.items()]
    for target,keys in shared:
        for key in keys:
            table=mapping['fileExtensions' if key.startswith('*.') else 'fileNames'];key=key.removeprefix('*.')
            assert key not in table,f'{key} already has a mark';table[key]=marks[target]
    aliases=sum(len(keys) for _,keys in shared);total=len(catalogue)+aliases+len(mapping['icons'])
    assert total<=512,total
    (root/'icons/file.svg').write_text(svg(p('M3 1.5h7l3 3v10H3z',COLORS['ink'],1.4)+p('M10 1.5v3h3',COLORS['ink'],1.3)),encoding='utf-8',newline='\n')
    # Approved kraft folder pair: shared baseline, translucent face and open flap.
    folders={'folder': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="#A3763A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.25 12V4.25q0-1 1-1H5.5c.9 0 1.1 1.5 2 1.5h5.25q1 0 1 1V12q0 1-1 1h-9.5q-1 0-1-1Z" fill="#A3763A" fill-opacity=".3"/></svg>\n', 'folder-open': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="#A3763A" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 13H3.25q-1 0-1-1V4.25q0-1 1-1H5.5c.9 0 1.1 1.5 2 1.5h4.75q1 0 1 1v2H6Z" fill="#A3763A" fill-opacity=".15"/><path d="M6 7.75h7.95q.8 0 .58.77l-1.06 3.71q-.22.77-1.02.77H4.5Z" fill="#A3763A" fill-opacity=".3"/></svg>\n'}
    for name,asset in folders.items():
        (root/f'icons/{name}.svg').write_text(asset,encoding='utf-8',newline='\n')
    (root/'icons/theme.json').write_text(json.dumps(mapping,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    (root/'icons/catalogue.json').write_text(json.dumps(catalogue,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    lines=['# Paper Fold 2 · File coverage / 文件覆盖','',f'{len(catalogue)} individual file marks; one honey-kraft folder family. / {len(catalogue)} 个独立文件图标；文件夹统一牛皮纸金棕色。','',
    'Exact filename first, then the longest known suffix, case-insensitive. Unknown files use the neutral paper mark. / 优先匹配完整文件名，再匹配最长已知后缀，不区分大小写。未知文件使用中性纸页。','',
    'These are filename-based visual associations, not content detection. `.h` uses C, `.m` uses MATLAB, `.mm` uses Objective-C++, `.ts` uses TypeScript, `.v` uses Verilog, and `.key` uses a private key. / 图标依据名称匹配，不分析内容；以上多义后缀按列出的默认含义显示。','',
    '| Match / 匹配 | Meaning / 含义 | SVG |','|---|---|---|']
    for r in catalogue:lines.append(f"| `{r['key'] if r['kind']=='name' else '*.'+r['key']}` | {r['label']} | [SVG](../{r['path']}) |")
    lines+=['','## Shared marks / 共用图标','',f'{aliases} more files use the mark of a related file above. / 另有 {aliases} 种文件沿用上表中相关文件的图标。','',
    '| Match / 匹配 | Uses / 沿用 | SVG |','|---|---|---|']
    for target,keys in shared:lines.append(f"| {' '.join(f'`{k}`' for k in keys)} | `{target}` | [SVG](../{marks[target]}) |")
    (root/'icons/COVERAGE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print(f"Paper Fold 2: {len(catalogue)} marks + {aliases} aliases + {len(mapping['icons'])} defaults = {total} mappings ({len(mapping['fileExtensions'])} suffixes, {len(mapping['fileNames'])} names)")

if __name__=='__main__':build()
