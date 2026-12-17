"""Builds index.html for GitHub Pages. Run train.py first."""
import json, re, joblib

m = joblib.load('house_price_model.pkl')
pre, reg = m.named_steps['preprocessor'], m.named_steps['regressor']
scaler, enc = pre.named_transformers_['num'], pre.named_transformers_['cat']
locs, furn = enc.categories_
w = reg.coef_.tolist()
data = dict(mean=scaler.mean_.tolist(), scale=scaler.scale_.tolist(),
            base=float(reg.intercept_), num=w[:3],
            loc=dict(zip(locs, w[3:3 + len(locs)])),
            furn=w[3 + len(locs):])

js = 'const MODEL = ' + json.dumps(data) + ''';

        function predict(bedrooms, baths, size, location, furnished) {
            let y = MODEL.base + MODEL.loc[location] + MODEL.furn[furnished ? 1 : 0];
            [bedrooms, baths, size].forEach((v, i) => {
                y += MODEL.num[i] * (Math.log1p(v) - MODEL.mean[i]) / MODEL.scale[i];
            });
            return Math.expm1(y);
        }
'''
html = open('templates/index_minimalist.html', encoding='utf-8').read()
options = ''.join(f'<option value="{l}">{l}</option>' for l in locs if l != 'Other')
html = re.sub(r'\{% for.*?endfor %\}', lambda _: options, html, flags=re.S)
html = html.replace('<script>', '<script>\n        ' + js, 1)
local = '''try {
                const size = Math.trunc(sizeInSqFt);
                if (!(bedrooms >= 0 && baths >= 0 && size >= 0)) {
                    showError('Enter valid numbers for bedrooms, bathrooms and size');
                    return;
                }
                loading.classList.remove('visible');
                displayResults({
                    predicted_price: predict(bedrooms, baths, size, location, is_furnished),
                    input: { bedrooms, baths, size, location }
                }, askingPrice, sizeInput, unit);
            } catch (error) {
                showError(error.message);
            }
        });'''
html, n = re.subn(r"try \{\s*const response = await fetch.*?Network error.*?\}\s*\}\);", lambda _: local, html, flags=re.S)
assert n == 1
open('index.html', 'w', encoding='utf-8').write(html)
