@echo off
REM Rebuilds main.pdf. Double-click this file, or run "build" in a terminal here.
REM Missing figures appear as "MISSING FIGURE" boxes instead of stopping the build.
cd /d "%~dp0"
set "PATH=%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64;%PATH%"
set "TEX=\AtBeginDocument{\let\origig\includegraphics\renewcommand\includegraphics[2][]{\IfFileExists{#2}{\origig[#1]{#2}}{\fbox{\parbox{0.6\linewidth}{\centering MISSING FIGURE\\\texttt{\detokenize{#2}}}}}}}\input{main}"
pdflatex -interaction=nonstopmode -jobname=main "%TEX%" >nul
pdflatex -interaction=nonstopmode -jobname=main "%TEX%" >nul
findstr /b /c:"!" main.log && (echo Build had errors - see main.log & pause & exit /b 1)
echo Built main.pdf
start "" main.pdf
