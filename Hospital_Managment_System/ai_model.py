from sklearn.tree import DecisionTreeClassifier

X = [
    [1,0,0],
    [1,1,0],
    [0,1,1],
    [0,0,1]
]

y = ["General", "General", "Cardiology", "Cardiology"]

model = DecisionTreeClassifier()
model.fit(X, y)

def predict(text):
    fever = 1 if "fever" in text else 0
    cough = 1 if "cough" in text else 0
    chest = 1 if "chest" in text else 0

    return model.predict([[fever, cough, chest]])[0]
