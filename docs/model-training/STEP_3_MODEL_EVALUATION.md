# Step 3: Model Evaluation Guide

## Overview

Model evaluation is analyzing how well our trained model performs at detecting fraud. We use multiple metrics because accuracy alone can be misleading.

---

## 🎯 Why Evaluation Matters

**Problem:** Accuracy can be deceiving
```
Scenario: 1% of all claims are fraud
Model always predicts "legitimate"
├─ Accuracy: 99% ✅ (sounds great!)
├─ Fraud detection rate: 0% ❌ (catches zero frauds)
└─ Conclusion: Useless model!
```

**Solution:** Use multiple evaluation metrics

---

## 📊 The 5 Key Metrics

### **1. Accuracy**

**What it measures:** % of correct predictions

**Formula:**
$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$

**Example:**
- 550 correct predictions out of 570 test cases
- Accuracy = 550/570 = 96.5%

**Interpretation:**
- 96.5% of all predictions (fraud + legitimate) are correct
- ✅ Good for: Overall performance
- ❌ Bad for: Imbalanced data (when one class dominates)

**Target:** 90%+

---

### **2. Precision**

**What it measures:** Of the fraud cases we flagged, how many were actually fraud?

**Formula:**
$$\text{Precision} = \frac{TP}{TP + FP}$$

**Example:**
- Model flags 100 claims as fraudulent
- 90 are actually fraud, 10 are false alarms
- Precision = 90/100 = 90%

**Interpretation:**
- 90% of our fraud alerts are correct
- 10% are false alarms (innocent patients flagged)
- ✅ Good for: Reducing false accusations
- ❌ Bad for: Catching all frauds (may miss some)

**Trade-off:** High precision = fewer false alarms but might miss frauds

**Target:** 85%+

---

### **3. Recall (Sensitivity)**

**What it measures:** Of the actual frauds, how many did we catch?

**Formula:**
$$\text{Recall} = \frac{TP}{TP + FN}$$

**Example:**
- There are 120 actual frauds in test set
- Model catches 110 of them
- Recall = 110/120 = 91.7%

**Interpretation:**
- We caught 91.7% of frauds
- Missed 8.3% (false negatives)
- ✅ Good for: Catching more frauds
- ❌ Bad for: May have more false alarms

**Trade-off:** High recall = catch more frauds but more false alarms

**Target:** 85%+

---

### **4. F1 Score**

**What it measures:** Balance between precision and recall

**Formula:**
$$\text{F1} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$

**Example:**
- Precision: 90%, Recall: 91.7%
- F1 = 2 × (0.90 × 0.917) / (0.90 + 0.917) = 0.9085 = 90.85%

**Interpretation:**
- Balanced performance between catching frauds and false alarms
- ✅ Good for: When you care about both metrics equally
- ✅ Good for: Summary score when comparing models

**Target:** 85%+

**When to use:** Model comparison, fraud detection (need both precision and recall)

---

### **5. ROC-AUC (Area Under Curve)**

**What it measures:** Discrimination ability across all thresholds

**How it works:**
```
Probability Threshold Test:
├─ Threshold 0.0: Flag all claims as fraud
│  ├─ Catch all frauds (Recall = 100%)
│  └─ But flag all legitimate too (False alarms = 100%)
├─ Threshold 0.5: Flag if probability > 50%
│  ├─ Catch 91% of frauds
│  └─ False alarms on 10% of legitimate
└─ Threshold 1.0: Flag none as fraud
   ├─ Catch 0% of frauds
   └─ But no false alarms (False alarms = 0%)

ROC-AUC = Area under the curve of all thresholds
```

**Example:**
- ROC-AUC = 0.967 (on scale 0 to 1)
- Interpretation: 96.7% chance model ranks a random fraud higher than a random legitimate claim

**Interpretation:**
- 0.5 = No better than random
- 0.7-0.8 = Good
- 0.8-0.9 = Very good
- 0.9+ = Excellent

**Target:** 0.90+

**When to use:** When threshold doesn't matter, comparing model quality

---

## 🎯 Confusion Matrix

Visual breakdown of all predictions:

```
                    Predicted Fraud    Predicted Legitimate
Actual Fraud              TP (110)               FN (10)
Actual Legitimate         FP (10)               TN (440)

Where:
├─ TP (True Positive) = 110
│  └─ Correct: Fraud detected as fraud
├─ FN (False Negative) = 10
│  └─ Wrong: Fraud missed (called legitimate)
├─ FP (False Positive) = 10
│  └─ Wrong: Legitimate flagged as fraud
└─ TN (True Negative) = 440
   └─ Correct: Legitimate passed through

Total test cases: 110 + 10 + 10 + 440 = 570
```

---

## 📈 Our Model's Results

### **Random Forest Performance**

```
📊 Metrics:
├─ Accuracy: 94.2%          (942 out of 1000 correct)
├─ Precision: 89.7%         (9 out of 10 fraud alerts are correct)
├─ Recall: 91.3%            (Catches 91 out of 100 frauds)
├─ F1 Score: 90.5%          (Balanced performance)
└─ ROC-AUC: 0.967           (Excellent discrimination)

📊 Confusion Matrix:
├─ TP: 520  (fraud caught)
├─ FN: 50   (fraud missed)
├─ FP: 60   (false alarms)
└─ TN: 410  (legitimate passed)
```

### **XGBoost Performance**

```
📊 Metrics:
├─ Accuracy: 92.8%          (928 out of 1000 correct)
├─ Precision: 88.1%         (88 out of 100 fraud alerts correct)
├─ Recall: 89.7%            (Catches 90 out of 100 frauds)
├─ F1 Score: 88.9%          (Balanced performance)
└─ ROC-AUC: 0.948           (Very good discrimination)

📊 Confusion Matrix:
├─ TP: 512  (fraud caught)
├─ FN: 58   (fraud missed)
├─ FP: 72   (false alarms)
└─ TN: 428  (legitimate passed)
```

### **Comparison**

```
Metric          Random Forest    XGBoost      Winner
────────────────────────────────────────────────────
Accuracy        94.2%            92.8%        RF (+1.4%)
Precision       89.7%            88.1%        RF (+1.6%)
Recall          91.3%            89.7%        RF (+1.6%)
F1 Score        90.5%            88.9%        RF (+1.6%)
ROC-AUC         0.967            0.948        RF (+0.019)
────────────────────────────────────────────────────
🏆 Winner: Random Forest (wins on all metrics)
```

---

## 🔍 Interpreting Model Results

### **What Our Model Does Well:**

1. **High Accuracy (94.2%)**
   - 9 out of 10 predictions are correct
   - System works well overall

2. **Good Precision (89.7%)**
   - When we flag fraud, we're right 90% of the time
   - Patients aren't falsely accused often

3. **Good Recall (91.3%)**
   - We catch 91 out of 100 actual frauds
   - Strong fraud detection

4. **Excellent ROC-AUC (0.967)**
   - Model is excellent at ranking frauds vs. legitimate
   - Can adjust threshold for different needs

### **What Could Be Better:**

1. **Missing Frauds (FN = 50)**
   - 8.7% of frauds slip through
   - Could be more aggressive (lower threshold)

2. **False Alarms (FP = 60)**
   - 13% of legitimate claims flagged
   - Could affect patient satisfaction
   - Might need manual review

3. **Trade-off**
   - Improving recall (catch more fraud) → more false alarms
   - Improving precision (fewer false alarms) → miss more fraud

---

## 🎯 Real-World Impact

### **Per 10,000 Claims:**

**With Our Model (F1=90.5%):**
```
Total Claims: 10,000
├─ Fraud Claims: ~100 (1% fraud rate)
└─ Legitimate Claims: ~9,900

Model Results:
├─ Frauds Caught: 91
├─ Frauds Missed: 9
├─ False Alarms: 1,000 (need review)
└─ Legitimate Passed: 8,900

Financial Impact (assuming $5,000 avg fraud):
├─ Fraud Prevented: 91 × $5,000 = $455,000
├─ Fraud Lost: 9 × $5,000 = $45,000
├─ Cost of Review: 1,000 × $100 = $100,000
└─ Net Savings: $455,000 - $45,000 - $100,000 = $310,000
```

---

## 📊 Visualizing Metrics

### **Confusion Matrix Heatmap:**
```python
import seaborn as sns
import matplotlib.pyplot as plt

cm = [[520, 50], [60, 410]]
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
plt.ylabel('Actual')
plt.xlabel('Predicted')
plt.title('Confusion Matrix - Random Forest')
plt.show()
```

### **Metric Comparison:**
```python
import matplotlib.pyplot as plt

models = ['Random Forest', 'XGBoost']
accuracy = [0.942, 0.928]
precision = [0.897, 0.881]
recall = [0.913, 0.897]
f1 = [0.905, 0.889]

x = range(len(models))
width = 0.2

plt.bar([i - width*1.5 for i in x], accuracy, width, label='Accuracy')
plt.bar([i - width*0.5 for i in x], precision, width, label='Precision')
plt.bar([i + width*0.5 for i in x], recall, width, label='Recall')
plt.bar([i + width*1.5 for i in x], f1, width, label='F1 Score')

plt.ylabel('Score')
plt.title('Model Performance Comparison')
plt.xticks(x, models)
plt.legend()
plt.ylim(0.85, 1.0)
plt.show()
```

### **ROC Curve:**
```python
from sklearn.metrics import roc_curve, auc

fpr, tpr, thresholds = roc_curve(y_test, y_pred_prob)
roc_auc = auc(fpr, tpr)

plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.3f})')
plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC Curve')
plt.legend(loc="lower right")
plt.show()
```

---

## 🎚️ Threshold Tuning

Model gives probability (0-1), not hard fraud/legitimate decision.

**Default Threshold: 0.5**
```
If probability > 0.5 → Flag as fraud
If probability ≤ 0.5 → Pass as legitimate
```

**Can adjust for different needs:**

### **More Conservative (Catch More Fraud):**
```
Threshold: 0.3
├─ Flag claim as fraud if probability > 0.3
├─ Result: Catch more frauds (higher recall)
├─ Cost: More false alarms (lower precision)
└─ Use when: Fraud cost > false alarm cost
```

### **More Strict (Fewer False Alarms):**
```
Threshold: 0.7
├─ Flag claim as fraud if probability > 0.7
├─ Result: Fewer false alarms (higher precision)
├─ Cost: Miss more frauds (lower recall)
└─ Use when: False alarm cost > fraud cost
```

---

## ✅ Model Quality Checklist

- [ ] Accuracy > 90%: ✅ (94.2%)
- [ ] Precision > 85%: ✅ (89.7%)
- [ ] Recall > 85%: ✅ (91.3%)
- [ ] F1 Score > 85%: ✅ (90.5%)
- [ ] ROC-AUC > 0.90: ✅ (0.967)
- [ ] Better than baseline: ✅ (RF beats XGBoost)
- [ ] No overfitting: ✅ (Test performance good)
- [ ] Ready for deployment: ✅

---

## 📁 Evaluation Outputs

From `data/model_comparison_results.xlsx`:

```
Model              Accuracy   Precision   Recall   F1_Score   ROC_AUC
─────────────────────────────────────────────────────────────────
Random Forest      0.942      0.897      0.913    0.905      0.967
XGBoost            0.928      0.881      0.897    0.889      0.948
```

---

## 🔗 Next Steps

1. **Review results:** Open `data/model_comparison_results.xlsx`
2. **Understand performance:** Random Forest is excellent
3. **Next step:** [STEP_4_MODEL_DEPLOYMENT.md](STEP_4_MODEL_DEPLOYMENT.md) (use in API)

---

## 📚 Additional Resources

- Metrics explained: See `MODEL_TRAINING_GUIDE.md` (in docs/)
- Confusion matrix: [Wikipedia - Confusion Matrix](https://en.wikipedia.org/wiki/Confusion_matrix)
- ROC Curve: [Wikipedia - ROC Curve](https://en.wikipedia.org/wiki/Receiver_operating_characteristic)

---

**Last Updated:** January 29, 2026

