"""Survival on the Titanic competition of Kaggle: analysis, features, cross-validation and submissions.

- data: the passenger lists, their SHA-256 and the reader of the CSV files;
- synthetic: the invented passengers of the Gravy Boat, for the demo and the tests;
- eda: the empty fields, survival by each main variable and the charts;
- features: feature engineering as scikit-learn transformers;
- models: the models compared, each in a pipeline from the raw columns;
- evaluate: stratified cross-validation, the search, the learning curve, importance and errors;
- submission: the submission file and the check of its format;
- log: the log of submissions, submissions.md;
- notebook: the notebook for Kaggle, with this package inside;
- cli, demo and terminal: the terminal interface.
"""
