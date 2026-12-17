"""A presentation suitable for showing the methodology before real NASA data are run."""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pathlib import Path

ROOT=Path(__file__).parent
p=Presentation();p.slide_width=Inches(13.333);p.slide_height=Inches(7.5)
NAVY=RGBColor(13,29,49);PANEL=RGBColor(28,52,70);TEAL=RGBColor(89,195,205);PALE=RGBColor(235,244,248);GOLD=RGBColor(235,186,108)

def text(s,x,y,w,h,txt,sz=21,color=PALE,bold=False):
    tb=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    f=tb.text_frame;f.word_wrap=True
    r=f.paragraphs[0].add_run();r.text=txt;r.font.name='Aptos';r.font.size=Pt(sz);r.font.bold=bold;r.font.color.rgb=color
    return tb

def slide(title,num):
    s=p.slides.add_slide(p.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=NAVY
    b=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(.75),Inches(.6),Inches(.09),Inches(.66))
    b.fill.solid();b.fill.fore_color.rgb=TEAL;b.line.fill.background()
    text(s,1,.49,11,.3,'KEPLER · EXOPLANET MACHINE LEARNING',11,TEAL,True)
    text(s,1,1.02,11,.7,title,29,PALE,True)
    text(s,1,7.03,11,.22,'UNIVERSITY RESEARCH PROJECT   |   METHODOLOGY PREVIEW · NOT EXPERIMENTAL RESULTS',10,RGBColor(136,164,187))
    text(s,12.18,7.0,.5,.24,str(num).zfill(2),11,RGBColor(136,164,187))
    return s

def bullet(s,items,sz=22,start=2.2,step=.87):
    for i,item in enumerate(items): text(s,1.15,start+i*step,11,.72,'•  '+item,sz)

s=slide('Beyond Our Solar System',1)
text(s,1.15,2.38,11.1,1.5,'Classifying NASA Kepler transit-like signals with machine learning',32,PALE,True)
text(s,1.15,4.82,11,.65,'Part I: EDA & data quality     →     Part II: fair model evaluation',23,TEAL)
s=slide('What does Kepler actually observe?',2)
# physical transit diagram: glow star disk, small dark planet and light curve bars
sh=s.shapes.add_shape(MSO_SHAPE.OVAL,Inches(1.5),Inches(2.3),Inches(2.5),Inches(2.5))
sh.fill.solid();sh.fill.fore_color.rgb=GOLD;sh.line.fill.background()
sh=s.shapes.add_shape(MSO_SHAPE.OVAL,Inches(2.55),Inches(3.04),Inches(.65),Inches(.65))
sh.fill.solid();sh.fill.fore_color.rgb=NAVY;sh.line.color.rgb=RGBColor(98,125,153)
text(s,4.9,2.15,7.2,.75,'Planet crosses the star from our viewpoint',22,PALE,True)
text(s,4.9,3.1,7.4,.82,'A small portion of starlight is blocked.',21)
text(s,4.9,4.05,7.4,.82,'The telescope records a periodic brightness dip.',21)
text(s,1.4,5.53,10.9,.52,'A transit-like dip is evidence worth investigating — NOT automatic planet confirmation.',19,TEAL)
s=slide('Our research question',3)
bullet(s,['What do the astronomical measurements reveal about each class?',
          'Can ML predict CONFIRMED, CANDIDATE or FALSE POSITIVE?',
          'Does the model generalize to signals around unseen host stars?'],23,2.25,1.07)
s=slide('Data source and structure',4)
bullet(s,['NASA Exoplanet Archive — Kepler Q1–Q17 DR25 KOI release',
          'One row = one Kepler Object of Interest (transit-like signal)',
          'Several KOIs may share the same host star',
          'Official TAP query, SHA-256 checksum and dataset provenance'],21,2.1,.92)
s=slide('What the telescope and catalog measure',5)
cards=[('Orbital period','Days between repeated transits'),('Transit depth','Brightness decrease, measured in ppm'),('Transit duration','Hours spent crossing the visible star'),('Signal-to-noise ratio','How distinct the event is from noise'),('Stellar temperature','Estimated host temperature in K'),('Stellar radius','Size of the host star, in solar radii')]
for i,(title,sub) in enumerate(cards):
 x=1.05+(i%3)*4.04;y=2.15+(i//3)*1.82
 sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(y),Inches(3.68),Inches(1.48))
 sh.fill.solid();sh.fill.fore_color.rgb=PANEL;sh.line.color.rgb=RGBColor(57,82,101)
 text(s,x+.19,y+.2,3.25,.43,title,18,TEAL,True)
 text(s,x+.19,y+.76,3.17,.58,sub,15,PALE)
s=slide('Part I · Analysis and cleaning',6)
bullet(s,['Inspect class balance, missing values and duplicates.',
          'Convert invalid physical measurements to missing; preserve real outliers.',
          'Study distributions, correlations and differences among classes.',
          'Produce cleaned data and visualizations with documented choices.'],20.5,2.08,.9)
s=slide('Part II · A fair ML experiment',7)
bullet(s,['Eight physical and stellar predictors; three catalog classes.',
          'Never include target labels, disposition flags or object IDs in features.',
          'Keep all observations from a host star on one side of the split.',
          'Learn imputation and scaling using training folds only.'],20.5,2.08,.9)
s=slide('Algorithms we compare',8)
bullet(s,['Majority-class baseline — the minimum meaningful benchmark',
          'Logistic regression — linear, interpretable model',
          'Decision tree — explainable nonlinear decisions',
          'Random forest — an ensemble of decision trees',
          'RBF SVM — a scale-sensitive nonlinear classifier'],20,2.02,.77)
s=slide('How we choose the winner',9)
bullet(s,['Split once by host star into training and untouched test groups.',
          'Use grouped 3-fold cross-validation on training data.',
          'Pick the model with highest training macro F1.',
          'Report held-out accuracy, macro F1, balanced accuracy and errors.'],20.5,2.1,.94)
s=slide('What we can—and cannot—claim',10)
bullet(s,['We can predict existing archive labels using measured features.',
          'We cannot independently confirm new planets from those predictions.',
          'CANDIDATE remains uncertain; Kepler detection has selection biases.',
          'External telescope data and original light curves are future work.'],20.5,2.08,.9)
s=slide('Deliverables and future demonstration',11)
bullet(s,['Documented Jupyter notebook covering Part I and Part II.',
          'Reproducible Python project with tests and versioned raw CSV.',
          'Generated technical report and oral presentation.',
          'Optional future website for exploring KOIs and showing predictions.'],20.5,2.1,.95)
text(s,1.12,6.38,11,.32,'Experimental scores appear only after running against the actual NASA DR25 catalog.',15,GOLD,True)
out=ROOT/'Project_Overview_Before_Real_Results.pptx';p.save(out)
print(out,len(p.slides),'slides')
