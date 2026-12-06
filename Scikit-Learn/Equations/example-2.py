#Import libraris
from random import randint
from sklearn.linear_model import LinearRegression

#create training dataset limits
TRAIN_SET_LIMIT = 1000
TRAIN_SET_COUNT = 100

#Create empty lists
TRAIN_INPUT = list()
TRAIN_OUTPUT = list()


# Generate training data
for _ in range(TRAIN_SET_COUNT):
    a = randint(0, TRAIN_SET_LIMIT)
    b = randint(0, TRAIN_SET_LIMIT)
    c = randint(0, TRAIN_SET_LIMIT)
    d = randint(0, TRAIN_SET_LIMIT)

    # Calculate output
    op = (7 * a) + (3 * b) + (4 * c) + (9 * d)

    TRAIN_INPUT.append([a, b, c, d])
    TRAIN_OUTPUT.append(op)

# Create and train the linear regression model
predictor = LinearRegression()
predictor.fit(X=TRAIN_INPUT, y=TRAIN_OUTPUT)

# Create testing data and predict
X_TEST = [[10, 20, 30, 40]]
outcome = predictor.predict(X=X_TEST)

# Get coefficients
coefficients = predictor.coef_

# Print results
print("Outcome: {}".format(outcome))
print("Coefficients: {}".format(coefficients))
