import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_csv('residential_final_filtered_org.csv')

# Group rare locations into "Other"
counts = df['location'].value_counts()
popular = counts[counts > 15].index
df.loc[~df['location'].isin(popular), 'location'] = 'Other'

for col in ['bedrooms', 'baths', 'size']:
    df[col] = np.log1p(df[col])

X = df[['bedrooms', 'baths', 'size', 'location', 'Is_furnished']]
y = np.log1p(df['price'])

preprocessor = ColumnTransformer([
    ('num', StandardScaler(), ['bedrooms', 'baths', 'size']),
    ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False),
     ['location', 'Is_furnished'])
])
model = Pipeline([('preprocessor', preprocessor), ('regressor', Ridge(alpha=1.0))])
model.fit(X, y)
joblib.dump(model, 'house_price_model.pkl')
print('Model saved')
