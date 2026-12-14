"""Final current evidence and publication inputs; no training or selection."""
from pathlib import Path
import json,hashlib,csv,shutil
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.special import expit,logit
from sklearn.calibration import calibration_curve
W=Path(__file__).resolve().parents[1];R=W.parent;D=W/'documentation';P=W/'research'
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=json.loads((W/'audit/inputs_before.json').read_text(encoding='utf8'));mismatch=[]
for row in before:
 path=R/row['path']
 if not path.is_file() or path.stat().st_size!=row['bytes'] or sha(path)!=row['sha256']:mismatch.append(row['path'])
record={'status':'PASS' if not mismatch else 'FAIL','original_files_checked':len(before),'mismatches':mismatch,'method':'Full SHA256 rehash and byte-length comparison against before-work inventory'}
(W/'audit/originals_verification.json').write_text(json.dumps(record,indent=2));assert not mismatch,mismatch
shutil.copyfile(W/'audit/originals_verification.json',D/'evidence/originals_verification.json')
roles=json.loads((P/'roles.json').read_text(encoding='utf8'));indices=np.array(roles['calibration_selection']);raw=np.load(P/'NoGeo_val.npy')[indices];y=pd.read_parquet(R/'wp3/reference/wp2/prepared_data/y_val.parquet').is_fraud.to_numpy()[indices];candidates=json.loads((P/'NoGeo_calibration_candidates.json').read_text(encoding='utf8'))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
fig,ax=plt.subplots(figsize=(7,4.7));reliability=[]
for c,color in zip(candidates,['#8d9eb7','#416da8','#aa5366']):
 q=raw if c['method']=='identity' else expit(c['coefficient']*logit(np.clip(raw,1e-12,1-1e-12))+c['intercept']) if c['method']=='platt' else np.interp(raw,c['x'],c['y'])
 fraction,mean=calibration_curve(y,q,n_bins=10,strategy='uniform');ax.plot(mean,fraction,'o-',label=c['method'],color=color,ms=4);reliability.append({'method':c['method'],'mean':mean.tolist(),'fraction':fraction.tolist()})
ax.plot([0,1],[0,1],ls='--',color='#6b7280');ax.legend(frameon=False);ax.set(xlabel='Mean predicted probability',ylabel='Observed positive fraction',title='NoGeo | calibration method-selection development');fig.tight_layout()
for ext in ['png','svg','pdf']:fig.savefig(D/'figures'/('development_calibration_methods.'+ext),dpi=300,bbox_inches='tight')
plt.close(fig);(D/'evidence/development_reliability.json').write_text(json.dumps({'population':len(indices),'n_bins':10,'strategy':'uniform','methods':reliability},indent=2))
inventory=list(csv.DictReader((D/'FIGURE_INVENTORY.csv').open()));inventory=[x for x in inventory if x['id']!='development_calibration_methods'];inventory.append({'id':'development_calibration_methods','title':'NoGeo three-method development reliability','png':'figures/development_calibration_methods.png','svg':'figures/development_calibration_methods.svg','pdf':'figures/development_calibration_methods.pdf','source':'Saved NoGeo calibration candidates and identical method-selection43223 development rows; no fitting','dpi':300})
with (D/'FIGURE_INVENTORY.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=inventory[0]);w.writeheader();w.writerows(inventory)
# Improve only prose spacing. Feature identifiers, model names and code remain intact.
replacements={'seed42':'seed 42','seed 42':'seed 42','all31':'all 31','about4.60':'about 4.60','about3.98':'about 3.98','threshold16.6132':'threshold 16.6132','on11December2026':'on 11 December 2026','original28':'original 28','recall91.00':'recall 91.00','source20':'source 20','NoGeo22':'NoGeo22','AP0.':'AP 0.','precision0.':'precision 0.','recall0.':'recall 0.','cost613':'cost 613','final86,445':'final 86,445','Original19':'Original 19','moves413':'moves 413','corrected17 moves1214':'corrected17 moves 1214','cost291':'cost 291','cost295':'cost 295','reached90':'reached 90','misses38':'misses 38','adds195':'adds 195','by109':'by 109','application:59':'application: 59','suites:WP1':'suites: WP1','passed21':'passed 21','and35':'and 35','same16':'same 16','tolerance1e-7':'tolerance 1e-7','across815':'across 815','covers259':'covers 259','Mostafa:original':'Mostafa: original','Raha:original':'Raha: original','Radmehr:original':'Radmehr: original','Avisa:original':'Avisa: original','internal28':'internal 28','corrective16':'corrective 16','Challenge13':'Challenge 13','engineers31':'engineers 31','original17':'original 17','with17':'with 17','historical22/50/49':'historical 22/50/49','tests;21':'tests; 21','workflows;35':'workflows; 35','checks;16':'checks; 16','Team:Mostafa':'Team: Mostafa'}
for name in ['report_content.py','build_short_documents.py']:
 path=D/'scripts'/name;text=path.read_text(encoding='utf8')
 for old,new in replacements.items():text=text.replace(old,new)
 path.write_text(text,encoding='utf8')
(W/'Fraud_Intelligence_Final_Summary_FA.md').write_text('''# خلاصه نهایی اصلاحیه Fraud Intelligence

نسخه WP3.1 v2، ۱۳ دسامبر ۲۰۲۶

مدل عملیاتی نهایی **XGBoost NoGeo با ۲۲ ویژگی** است. کالیبراسیون Platt به‌صورت مستقل روی داده توسعه برازش شده و آستانه تصمیم `q >= 0.08557672005586488` پیش از ارزیابی کامل Test تثبیت شده است. هیچ‌یک از نامزدها در بخش نهایی انتخاب توسعه به هدف یادآوری ۹۰٪ نرسیدند؛ انتخاب NoGeo مطابق قاعده جایگزین از پیش تعیین‌شده انجام شد. تفاوت‌های زوجی با Full عدم‌قطعیت دارند و برتری عمومی اثبات نشده است.

تعریف اصلی Mostafa شامل ۳۱ ویژگی و ۱۴ ویژگی رفتاری است: ۱۲ ویژگی تاریخچه کارت و دو نسبت `amt_to_category_ratio` و `amt_to_job_ratio`. آزمایش قبلی فقط ۱۲ مورد را حذف کرده بود؛ بنابراین مدل ۱۹‌ویژگی، حذف کامل رفتار نبود. مدل اصلاح‌شده NoBehavior با دقیقاً ۱۷ ویژگی واقعاً آموزش داده شد. سه مدل معتبر Full، NoGeo و NoTemporal پس از تطبیق داده، عضویت زمانی، پیش‌پردازش، نسخه‌ها، کد و پیش‌بینی‌ها دوباره استفاده شدند. نتایج قدیمی فقط در آرشیو تاریخی جداگانه حفظ شده‌اند.

در R07 اصلاح‌شده، NoBehavior17 دارای AP برابر 0.913648، Precision برابر 0.591411، Recall برابر 0.932302، F1 برابر 0.723724 و هزینه فرضی 613 است. جمعیت این آزمایش با جمعیت انتخاب عملیاتی و Test متفاوت است.

نتایج مدل عملیاتی روی Test تاریخی شامل 555719 تراکنش: AP برابر 0.937043، ROC-AUC برابر 0.998914، Precision برابر 0.773682، Recall برابر 0.910023 و F1 برابر 0.836332 است. شمارش‌ها: TN=553003، FP=571، FN=193 و TP=1952. هزینه فرضی `8FN+FP` برابر 2115 است. نسبت به نسخه عملیاتی قبلی، ۳۸ تقلب بیشتری شناسایی و ۱۹۵ هشدار اشتباه بیشتری ایجاد می‌شود؛ Precision و F1 کاهش یافته‌اند. Test قبلاً مشاهده شده و ارزیابی مستقل آینده‌نگر نیست.

هر پنج شناسه گزارش‌شده در داده اصلی برچسب تقلب دارند. با تاریخچه علّی کامل، چهار مورد شناسایی می‌شوند؛ مورد ۲۱٫۲۸ دلاری در هر دو نسخه یک منفی کاذب واقعی باقی می‌ماند. نبود تاریخچه، ۱۳ تا ۱۴ ویژگی را تغییر می‌دهد و چهار درصد گرد‌شده رابط قبلی را می‌توان در بازسازی‌های شروع سرد یا دسته پنج‌تراکنشی بازتولید کرد. درصد مورد دسامبر دقیقاً بازتولید نشد. درخواست‌های API و پایگاه داده اجرای اصلی در دسترس نبودند؛ نتایج بازسازی‌شده با نتایج گزارش‌شده کاربر تفکیک شده‌اند.

رشته شناسه با نمایش علمی و مقدار عددی JSON رد می‌شوند. تبدیل عدد علمی گرد‌شده به رشته رقم، شناسه اصلی را بازنمی‌گرداند: هر پنج شناسه بازشده با کارت اصلی متفاوت بودند و هیچ تاریخچه قبلی همان کارت نداشتند. وقوع این خطا در اجرای اصلی ثابت نشده است. تاریخچه دسته شغلی و صنفی ممکن است همچنان موجود باشد؛ این سناریو با شروع کاملاً سرد یکسان نیست.

با تاریخچه یکسان، هر ۳۱ ویژگی آفلاین و زنده تطابق دارند. پیش‌بینی ۱۶ مورد در شش مسیر مدل بومی، اجراگر قابل‌حمل، بک‌اند، API، رابط اصلی و Streamlit تطابق دارد. مجموع 815054 پیش‌بینی Validation و Test مدل منتخب و 259335 پیش‌بینی مدل اصلاح‌شده ۱۷‌ویژگی بین اجراگرها بدون اختلاف بودند. توضیحات SHAP مربوط به حاشیه خام مدل هستند، نه علت تقلب یا تجزیه احتمال کالیبره‌شده.

۵۹ آزمون برنامه فعلی، ۲۲ آزمون WP1، ۵۰ آزمون تاریخی WP2 و ۴۹ آزمون تاریخی WP3 موفق بودند. ۲۱ جریان مرورگر و ۳۵ بررسی چیدمان در پنج اندازه موفق بودند. نصب از استخراج تمیز، اجرای عادی و نمایشی، Streamlit، استنتاج و SHAP واقعاً بررسی شدند و ۵۹ آزمون در محیط تازه نیز موفق بودند. سوابق تاریخچه مدل قدیمی بدون حذف داده رد می‌شوند و باید فضای جدید یا مهاجرت بررسی‌شده انتخاب شود.

رابط Avisa، هویت بصری، ناوبری، چیدمان‌ها و سبک‌های اصلی حفظ شده‌اند. تغییرات مربوط به مدل، اطلاعات علمی، اعتبارسنجی و هشدار تاریخچه هستند. فرم اصلی همچنان داده‌های جغرافیایی را دریافت می‌کند؛ NoGeo به معنای حذف جمع‌آوری جغرافیا یا اثبات عدالت نیست. نسخه‌های اصلی دست‌نخورده باقی مانده‌اند. اصلاح، یکپارچه‌سازی، بررسی و مستندسازی با کمک Codex انجام شده است.

آمادگی مهندسی برای نمونه محلی با شواهد اجرایی پشتیبانی می‌شود. اعتبار علمی و ارسال مسابقه همچنان مشروط به محدودیت داده مصنوعی، مشاهده قبلی Test، هدف توسعه محقق‌نشده، عدم قطعیت، حقوق داده، بررسی شرکت‌کنندگان و شرایط برگزارکننده است. هیچ انتشار عمومی یا استقرار انجام نشده است. فایل manifest شامل مسیر، اندازه و SHA-256 خروجی‌هاست.
''',encoding='utf8')
print('Original preservation',len(before),'files PASS; saved three-method reliability exported; current Persian summary prepared')
