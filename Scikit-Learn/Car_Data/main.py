# Importing required libraries
import pandas as pd

# Loading dataset and removing rows with missing values
dataset = pd.read_csv("cardata.csv")
dataset = dataset.dropna()
print(dataset.head())

# Creating target: price category (Low, Medium, High) with equal number of cars
dataset['price_category'] = pd.qcut(dataset['Selling_Price'], q=3, labels=['Low', 'Medium', 'High'])

# Converting text columns (Fuel_Type, Seller_Type, Transmission) into numbers
dataset = pd.get_dummies(dataset, columns=['Fuel_Type', 'Seller_Type', 'Transmission'], drop_first=True)

# Selecting features (X) and target (y)
X = dataset.drop(columns=['Car_Name', 'Selling_Price', 'price_category']).values
y = dataset['price_category'].values

# Display shape of data
print('-' * 80)
print(f'Shape of X is {X.shape}\nShape of y is {y.shape}')

# Splitting dataset into training and testing sets
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0, stratify=y
)

print('-' * 80)
print(f"Length of X_train: {len(X_train)}\nLength of X_test: {len(X_test)}")
print(f"Length of y_train: {len(y_train)}\nLength of y_test: {len(y_test)}")

# Feature scaling: fit on training data, then transform test data
from sklearn.preprocessing import StandardScaler
sc = StandardScaler()
X_train = sc.fit_transform(X_train)
X_test = sc.transform(X_test)

from sklearn.metrics import accuracy_score


# ============================================================
# 1. Support Vector Machine (SVM)
# ============================================================
from sklearn.svm import SVC
classifier = SVC()
print(classifier)

# Train model
classifier.fit(X_train, y_train)

# Predict test data
y_pred = classifier.predict(X_test)

# Evaluate accuracy
print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))


# ============================================================
# 2. Logistic Regression
# ============================================================
from sklearn.linear_model import LogisticRegression
classifier = LogisticRegression(max_iter=1000)
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))


# ============================================================
# 3. Naive Bayes
# ============================================================
from sklearn.naive_bayes import GaussianNB
classifier = GaussianNB()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))


# ============================================================
# 4. Decision Tree Classifier
# ============================================================
from sklearn.tree import DecisionTreeClassifier
classifier = DecisionTreeClassifier()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))


# ============================================================
# 5. Random Forest Classifier
# ============================================================
from sklearn.ensemble import RandomForestClassifier
classifier = RandomForestClassifier()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))


# ============================================================
# 6. K-Nearest Neighbors (KNN)
# ============================================================
# KNN classifies a car by majority vote of its 5 most similar training cars.
from sklearn.neighbors import KNeighborsClassifier
classifier = KNeighborsClassifier(n_neighbors=5)
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))


# ============================================================
# 7. Gradient Boosting Classifier
# ============================================================
# Gradient Boosting builds trees one after another, each fixing the previous errors.
from sklearn.ensemble import GradientBoostingClassifier
classifier = GradientBoostingClassifier()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n' + '-' * 20 + 'Accuracy Score on the Test set' + '-' * 20)
print("{:.0%}".format(accuracy_score(y_test, y_pred)))
