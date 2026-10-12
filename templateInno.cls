\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{templateInno}[2023/10/31 Latex class for research and developments documentation at Technology and Strategy Innolab department.]

%\DeclareOption*{\PassOptionsToClass{\CurrentOption}{scrreprt}}
%\ProcessOptions \relax

%% General
\LoadClass[a4paper,twoside=no,10pt]{scrreprt}
\RequirePackage[utf8]{inputenc}
\RequirePackage[T1]{fontenc}
\RequirePackage{lmodern}
\RequirePackage[french]{babel}

\RedeclareSectionCommand[style=section]{chapter} % remove pagebreak after chapter

% TandS options specific to document
\usepackage{collcell}% to extract cell value from tabular array
\newcommand{\foo}[1]{\renewcommand{\foo}{#1}} % number of last revision extracted
\RequirePackage{l3keys2e}
\DeclareKeys{
documentTitle.store = \documentTitle,
projectName.store = \projectName,
projectReference.store = \projectReference,
projectClient.store = \projectClient,
classificationLevel.store = \classificationLevel
}
\SetKeys{
documentTitle = ,
projectName = ,
projectReference = ,
projectClient = ,
classificationLevel = Public,
}
\ProcessKeyOptions
\title{\documentTitle}


% typesetting and hyperlinks
\RequirePackage[hidelinks]{hyperref}
\RequirePackage{url}

%% Figures
\RequirePackage{graphicx}      % include this line if your document contains figures
\RequirePackage{tikz,pgfplots}
\pgfplotsset{compat=1.18}
\usetikzlibrary{calc,positioning,shapes,arrows}
\RequirePackage{xcolor}

%% Maths
\RequirePackage{amsmath,amssymb}
\RequirePackage[makeroom]{cancel} % for diagonal lines to cross terms in equations

%% Format
\usepackage
[
        a4paper,% other options: a3paper, a5paper, etc
        left=1.75cm,
        right=1.75cm,
        top=2.7cm,
        bottom=3cm,
        % use vmargin=2cm to make vertical margins equal to 2cm.
        % us  hmargin=3cm to make horizontal margins equal to 3cm.
        % use margin=3cm to make all margins  equal to 3cm.
]
{geometry}
\RequirePackage[sfdefault,lf]{carlito} % font similar to calibri
\RequirePackage{array} % to have fixed-width columns in tabular
\newcolumntype{M}[1]{>{\centering\arraybackslash}m{#1}} % fixed center column
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}} % ragged left center column
\RequirePackage{lastpage}
\RequirePackage{scrlayer-scrpage} % customize header and footer
\definecolor{tnsfontcolor}{RGB}{52,90,138}
\definecolor{tnsfontcolor2}{RGB}{79,129,189}
\definecolor{tnsfontcolor3}{RGB}{89,89,89}
\addtokomafont{chapter}{\color{tnsfontcolor}}
\addtokomafont{section}{\color{tnsfontcolor2}}
\addtokomafont{subsection}{\color{tnsfontcolor3}}
%\addtokomafont{subsubsection}{\color{tnsfontcolor3}}
\addtokomafont{chapterprefix}{\color{tnsfontcolor}}
\newkomafont{sectionprefix}{\color{tnsfontcolor2}}
\newkomafont{subsectionprefix}{\color{tnsfontcolor3}}
%\newkomafont{subsubsectionprefix}{\color{tnsfontcolor3}}

% front page (https://tex.stackexchange.com/questions/388154/redefine-titlepage-in-custom-class)
\renewcommand*{\maketitle}{%
\begin{titlepage}
\begin{tikzpicture}[overlay,remember picture, 
    shift={($(current page.south west)$)}
    ]
    % contour
    \fill[shade,left color={rgb,255:red,79;green,155;blue,231},right color={rgb,255:red,60;green,84;blue,156}] (0,0) rectangle (\paperwidth,\paperheight);
    \fill[white, rounded corners=2mm] (1.1cm,1.1cm) rectangle (\paperwidth-1.1cm,\paperheight-1.1cm);
    % Englab logo
    \node at (\paperwidth/2,\paperheight-3.2cm) {\includegraphics[height=2.2cm]{_classimg/_Englab.PNG}};
    % title
    \node[tnsfontcolor,font=\Huge, scale=36/25, text width=0.5*\paperwidth, align = center] at (\paperwidth/2,0.65\paperheight) {\textbf{\documentTitle}}; % scaled to fontsize 36 from fontsize \Huge=25
    % identification projet
    \node[black!50] (proj) at (\paperwidth/2,0.5*\paperheight) {\LARGE Identification du projet};
    \node[below = 0.25cm of proj] {\begin{tabular}{|P{3.5cm}|P{3.5cm}|}
    \hline
    Référence & \projectReference \\
    \hline
    Nom & \projectName \\
    \hline
    Client & \projectClient \\
    \hline
    \end{tabular}};
    % classification level
    \node[black!50] (classif) at (\paperwidth/2,0.375*\paperheight) {\LARGE Niveau de classification : \classificationLevel \hspace{0.2cm} \raisebox{-.1cm}{\includegraphics[height=0.75cm]{_classimg/_classification_\classificationLevel.PNG}}};
    \node[text width=0.8*\paperwidth, below = 0.25cm of classif] {\textit{Pour plus de détails sur les niveaux de classification et sur les règles de gestion associées se référer à la procédure P2-PR-05.}};
    % versions
    \node (ver) at (\paperwidth/2,0.225*\paperheight) {\@author};
    \node[black!50, above=0.3cm of ver] {\LARGE Historique};
    \node[below=0.25cm of ver,text width=0.8*\paperwidth] {\small\textit{Catégorie de modifications :\\
    \begin{itemize}
    \item Catégorie A : modifications ne nécessitant qu'une relecture seule de l'utilisateur
    \item Catégorie B : modifications nécessitant une formation auprès des utilisateurs concernés
    \item Catégorie C : modifications nécessitant une mise en situation au poste de travail auprès des utilisateurs concernés
    \end{itemize}}};
\end{tikzpicture}
%This to align on the left the text and on the right the image\@author
\end{titlepage}
}



% footer
\cofoot{} % to remove page number
\cofoot*{} % to remove page number
\DeclareNewLayer[
  background,
  foot,
  addvoffset=-5mm,% moves the layer down
  addheight=20mm,% enlarges the height of the layer by 20mm
  hoffset=0pt,% to start at bottom left
  width=\paperwidth,
  mode=picture,
  contents={\putLL{\tikz{
    \fill[shade,left color={rgb,255:red,59;green,86;blue,159},right color={rgb,255:red,86;green,152;blue,210}]
      (0,0)--(0,\the\layerheight)--(0.8*\the\layerwidth,\the\layerheight) to[out=0,in=125] (0.82*\the\layerwidth, 0.9*\the\layerheight)--(0.9*\the\layerwidth, 0)--cycle; % (0,0)rectangle(\the\layerwidth,\the\layerheight
     \node[white] at (8,1.35) {\scriptsize \begin{tabular}{l}
     T\&S Technology \& Strategy Engineering, SAS au capital de 20 000 Euros\\
     Immatriculé au RCS de Strasbourg 502 192 149 - APE 71128 - TVA FR 07 502 192 149\\
     4 rue de Dublin - 67300 Schiltigheim\\
     Tel : +33(0)3 90 00 79 20 / Fax : +33(0)3 88 36 65 15
     \end{tabular}};
     \node[white] at (10.5,2.2) {\scriptsize {\thepage} / \pageref{LastPage}};
     \node[color = {rgb,255:red,31;green,73;blue,125}] at (19.7,1.3) {\scriptsize \textit{P2 - RM - 112 (v2.0)}};
  }}
}
]{foot.background}
\AddLayersAtBeginOfPageStyle{scrheadings}{foot.background} %Adding the Layer to the pagestyles
\AddLayersAtBeginOfPageStyle{plain.scrheadings}{foot.background}

% header
\DeclareNewLayer[
  background,
  head,
  addvoffset=2mm,% moves the layer up to have 0 at top
  addhoffset=40mm,% moves the layer up to have 0 at top
  addheight=0mm,% enlarges the height of the layer by 20mm
  hoffset=0pt,% to start at bottom left
  width=\paperwidth,
  mode=picture,
  contents={\putLL{\tikz{
   \fill[white](0,0)--(\paperwidth, 0.1);
   \node[font=\footnotesize, black!80] at (10.5,-1) {\begin{tabular}{ | M{4.25cm} | M{3.25cm} | M{1.75cm} | M{2cm} | M{4.75cm} | }
  \hline
  \textit{\textbf{Nom Document}} & \textit{\textbf{Projet}} & \textit{\textbf{Référence}} & \textit{\textbf{Version}} & \textit{\textbf{Niveau de classification}}\\
  \hline
  \documentTitle & \projectName & \projectReference & \foo & \classificationLevel \quad \raisebox{-.2\height}{\includegraphics[height=0.5cm]{_classimg/_classification_\classificationLevel.PNG}}\\
  \hline
\end{tabular}};
\node at (0.8,-1) {\includegraphics[width=0.75cm]{_classimg/_EngSAS.PNG}};
}}
}
]{header.background}
\AddLayersAtBeginOfPageStyle{scrheadings}{header.background} %Adding the Layer to the pagestyles
\AddLayersAtBeginOfPageStyle{plain.scrheadings}{header.background}


