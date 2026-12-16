[127.0.0.1:5000/predict](http://127.0.0.1:5000/predict) (POST)


```postman_json
{
    "surface": [80, 120, 65],
    "bedrooms": [2, 3, 1],
    "restrooms": [1, 2, 1]
}
```

RESPUESTA


```json
{
    "graph": "{\"data\": [{\"type\": \"bar\", \"x\": [\"House 1\", \"House 2\", \"House 3\"], \"y\": [1167.8284840563674, 1412.9233004574899, 926.3191089823213]}], \"layout\": {\"title\": {\"text\": \"Housing Price Prediction\"}, \"xaxis\": {\"title\": {\"text\": \"House\"}}, \"yaxis\": {\"title\": {\"text\": \"Price\"}}, \"showlegend\": false}}",
    "prediction": [
        1167.8284840563674,
        1412.9233004574899,
        926.3191089823213
    ]
}
```
