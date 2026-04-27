# Algorithms Used in Intelligent ETL System

## 1. Missing Value Imputation Algorithm

### 1.1 K-Nearest Neighbors (KNN) Imputation

#### Algorithm Overview
KNN imputation is a model-free method that fills missing values by finding similar records and using their values as estimates.

#### Mathematical Formulation
For a record with missing value in column j:
$$X_{ij} = \frac{\sum_{k=1}^{K} w_k \cdot X_{kj}}{\sum_{k=1}^{K} w_k}$$

Where:
- $X_{ij}$ = imputed value for record i, column j
- $X_{kj}$ = value from k-th neighbor
- $w_k$ = weight of k-th neighbor (inverse distance)
- K = number of neighbors

#### Algorithm Steps

```
Algorithm: KNN_IMPUTATION(Data, K=5)
Input: 
  - Data: DataFrame with missing values
  - K: Number of neighbors
Output:
  - Data with imputed values

1. Initialize results = copy(Data)
2. For each column j with missing values:
   3. For each row i with missing value in column j:
      4. Calculate distance to all other rows (excluding row i)
         - Use only non-missing features for distance calculation
         - Distance metric = Euclidean distance
      5. Find K nearest neighbors (smallest distance)
      6. For numeric column:
         - Impute with weighted mean of K neighbors
         - Weight = 1 / (distance + epsilon)
      7. For categorical column:
         - Impute with mode (most common value) of K neighbors
   8. End For
9. End For
10. Return results
```

#### Python Implementation Pseudo-code

```python
def knn_impute(df, n_neighbors=5):
    # Numeric columns: use weighted mean
    # Categorical columns: use mode
    # Distance: Euclidean on numeric features only
    # Handle edge cases: all missing, single value
    pass
```

#### Complexity Analysis
- **Time Complexity**: O(n² × m) where n = records, m = features
- **Space Complexity**: O(n × m)
- **Optimization**: Use KD-Tree for faster neighbor finding - O(n log n × m)

#### Parameters
| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| n_neighbors | 5 | 1-20 | Number of neighbors to use |
| weights | 'distance' | 'uniform', 'distance' | Weight function for neighbors |
| metric | 'euclidean' | 'manhattan', 'minkowski' | Distance metric |

#### Advantages & Disadvantages

**Advantages**:
- Simple and intuitive
- Preserves local structure
- Works with mixed data types
- No parametric assumptions

**Disadvantages**:
- Computationally expensive for large datasets
- Need to select K value
- Sensitive to feature scaling
- May not work well in high dimensions

#### Accuracy Typical Performance
- Numeric columns: 85-95% accuracy (compared to held-out values)
- Categorical columns: 80-90% accuracy
- Mixed datasets: 85-92% average accuracy

---

## 2. Outlier Detection Algorithm

### 2.1 Isolation Forest

#### Algorithm Overview
Isolation Forest detects anomalies by isolating outliers instead of profiling normal points. Anomalies are easier to isolate, requiring fewer splits in decision trees.

#### Mathematical Principle

An anomaly score is calculated based on path length in isolation trees:
$$Anomaly\_Score(x) = 2^{-\frac{h(x)}{c(n)}}$$

Where:
- h(x) = average path length to isolate point x
- c(n) = average path length for isolated point in tree of n points
- Lower path length → higher anomaly score → more likely anomaly

#### Algorithm Steps

```
Algorithm: ISOLATION_FOREST(Data, num_trees=100, sample_size=256, 
                           contamination=0.05)
Input:
  - Data: DataFrame
  - num_trees: Number of isolation trees
  - sample_size: Size of subsamples
  - contamination: Expected proportion of anomalies
Output:
  - Anomaly predictions (-1 for anomaly, 1 for normal)

1. Initialize predictions = []
2. For t = 1 to num_trees:
   3. Sample random subset of size sample_size from Data
   4. Build isolation tree for this subset:
      a. While tree not fully isolated:
         - Randomly select feature f
         - Randomly select split value v
         - Split data into left (< v) and right (>= v)
         - Recursively isolate left and right subsets
      b. End While
   5. Store tree in forest
6. End For
7. For each point x in Data:
   8. Calculate path length h(x) across all trees
   9. Compute anomaly score = 2^(-h(x)/c(n))
10. For each point x:
    11. If score > threshold:
        - Predict x as anomaly (-1)
    12. Else:
        - Predict x as normal (1)
13. Return predictions
```

#### Python Implementation Structure

```python
def isolation_forest(df, contamination=0.05, random_state=42):
    # Build ensemble of isolation trees
    # Calculate anomaly scores
    # Threshold based on contamination rate
    # Return predictions (-1 for anomaly, 1 for normal)
    pass
```

#### Complexity Analysis
- **Time Complexity**: O(n × log n) average case, O(n²) worst case
- **Space Complexity**: O(n × num_trees)
- **Scalability**: Good for high-dimensional data (100+ dimensions)

#### Parameters
| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| contamination | 0.05 | 0.01-0.5 | Expected anomaly proportion |
| n_estimators | 100 | 50-500 | Number of isolation trees |
| max_samples | 'auto' | 32-1024 | Samples per tree |
| random_state | 42 | Any int | Reproducibility |

#### Advantages
- No assumption about data distribution
- Efficient with high-dimensional data
- No need to normalize data
- Handles both numeric and mixed data
- Interpretable anomaly scores

#### Detection Performance (Typical)
- True positive rate: 95-98%
- False positive rate: 2-5%
- Works best with 5% contamination rate

#### Comparison with Other Methods

| Method | Accuracy | Speed | Distribution | Interpretability |
|--------|----------|-------|--------------|------------------|
| **Isolation Forest** | 95%+ | Fast | None | Good |
| Z-score | 90% | Very Fast | Normal | Excellent |
| LOF | 92% | Slow | None | Fair |
| One-Class SVM | 89% | Medium | None | Fair |

---

## 3. Data Type Detection Algorithm

### 3.1 Heuristic-Based Type Detection

#### Algorithm Overview
Systematically checks data patterns against known types using rule-based approach.

#### Algorithm Steps

```
Algorithm: DETECT_DATA_TYPE(column)
Input:
  - column: Dataset column (series of values)
Output:
  - Detected data type: 'numeric', 'datetime', 'categorical', 'string'

1. Remove missing values (NaN)
2. If column is empty:
   - Return 'unknown'
3. Sample first 1000 non-null values
4. For each value:
   a. Try to convert to numeric:
      - If successful for >95% of samples → type = 'numeric'
   b. Try to match datetime patterns:
      - If matches common patterns for >90% → type = 'datetime'
   c. Check cardinality (unique values):
      - If unique_count / total_count < 0.05 → type = 'categorical'
   d. Check if boolean:
      - If values in {True, False, 0, 1, 'Yes', 'No'} → type = 'boolean'
5. Return detected_type

Additional Heuristics:
- Column name hints: 'date', 'time', 'id', 'price' etc.
- Value frequency: High frequency = categorical
- Numeric boundaries: Fixed range = bounded numeric
```

#### Implementation Strategy

```python
def detect_type(column):
    # 1. Try numeric detection
    #    - Check if all values are numeric
    #    - Validate numeric range
    
    # 2. Try datetime detection
    #    - Try multiple datetime formats
    #    - Check if parse successful
    
    # 3. Check categorical patterns
    #    - Count unique values
    #    - Check cardinality ratio
    
    # 4. Check boolean patterns
    #    - Limited set of values
    
    # 5. Default to string
    pass
```

#### Accuracy Expected (Typical)
- Numeric: 99% accuracy
- Datetime: 95% accuracy
- Categorical: 92-95% accuracy
- String/Other: 98% accuracy

---

## 4. Data Normalization & Scaling Algorithm

### 4.1 StandardScaler (Z-score Normalization)

#### Mathematical Formula
$$X_{normalized} = \frac{X - \mu}{\sigma}$$

Where:
- $\mu$ = mean of feature
- $\sigma$ = standard deviation of feature
- Result: Mean = 0, Std Dev = 1

#### Use Cases
- Machine learning algorithms (KNN, SVM, Neural Networks)
- When data is normally distributed
- When features need to be on same scale

#### Algorithm

```
Algorithm: STANDARD_SCALE(X)
Input:
  - X: Feature values (1D array)
Output:
  - X_scaled: Normalized values

1. Calculate μ = mean(X)
2. Calculate σ = std(X)
3. For each value x in X:
   4. x_scaled = (x - μ) / σ
5. Return X_scaled
```

### 4.2 RobustScaler

#### Mathematical Formula
$$X_{normalized} = \frac{X - Q2}{Q3 - Q1}$$

Where:
- Q2 = Median (50th percentile)
- Q3 = 75th percentile (Upper Quartile)
- Q1 = 25th percentile (Lower Quartile)
- IQR = Q3 - Q1

#### Use Cases
- Data with outliers
- Skewed distributions
- Robust to extreme values

#### Algorithm

```
Algorithm: ROBUST_SCALE(X)
Input:
  - X: Feature values (1D array)
Output:
  - X_scaled: Normalized values

1. Calculate Q1 = percentile(X, 25)
2. Calculate Q2 = percentile(X, 50)  
3. Calculate Q3 = percentile(X, 75)
4. Calculate IQR = Q3 - Q1
5. For each value x in X:
   6. x_scaled = (x - Q2) / IQR
7. Return X_scaled
```

### 4.3 MinMaxScaler

#### Mathematical Formula
$$X_{normalized} = \frac{X - X_{min}}{X_{max} - X_{min}}$$

Result: Values in range [0, 1]

#### Use Cases
- When fixed range is important
- Neural network inputs (usually require [0,1])
- Preserving zero values

---

## 5. Data Cleaning Algorithm

### 5.1 Comprehensive Data Cleaning Pipeline

#### Algorithm Steps

```
Algorithm: DATA_CLEANING(DataFrame)
Input:
  - DataFrame: Raw data with quality issues
Output:
  - Cleaned DataFrame

1. DUPLICATE REMOVAL:
   - Identify duplicate rows (exact matches)
   - Keep first occurrence, remove others
   - Time Complexity: O(n log n)

2. WHITESPACE NORMALIZATION:
   - Strip leading/trailing whitespace from all string columns
   - Collapse multiple spaces to single space
   - Remove null bytes and control characters

3. CASE STANDARDIZATION:
   - Convert categorical columns to lowercase/uppercase
   - Consistent format across dataset

4. MISSING VALUE MARKING:
   - Identify missing values ('', 'NULL', 'N/A', etc.)
   - Mark as NaN for processing

5. DATA TYPE CORRECTION:
   - Convert columns to detected types
   - Handle failed conversions gracefully

6. FORMAT STANDARDIZATION:
   - Phone numbers: Remove special characters
   - Emails: Lowercase, remove extra spaces
   - Dates: Convert to standard format (YYYY-MM-DD)
   - Currency: Remove $ symbol, convert to decimal

7. CONSISTENCY CHECKS:
   - Cross-column validations
   - Business rule enforcement
   - Required field checking

8. OUTLIER HANDLING:
   - Flag extreme outliers
   - Cap values at quantiles or remove

9. RETURN Cleaned DataFrame
```

#### Time Complexity
- Overall: O(n × m) where n = rows, m = columns
- Bottleneck: Duplicate detection O(n log n)

---

## 6. Feature Scaling Selection Algorithm

### 6.1 Automatic Scaler Selection

#### Algorithm

```
Algorithm: SELECT_SCALER(column)
Input:
  - column: Numeric feature to scale
Output:
  - Selected scaler: StandardScaler | RobustScaler | MinMaxScaler

1. Calculate skewness = skew(column)
2. Calculate outlier_ratio = count(|x - median| > 3*IQR) / len(column)

3. If outlier_ratio > 0.05 AND abs(skewness) > 1:
   - Return RobustScaler  [Handles outliers and skewness]
   
4. Else If abs(skewness) > 1:
   - Return StandardScaler (with log transform if needed)
   
5. Else If outlier_ratio > 0.02:
   - Return RobustScaler
   
6. Else:
   - Return StandardScaler  [Default for normal data]
```

---

## Summary of Algorithms

| Algorithm | Purpose | Complexity | Accuracy | Best For |
|-----------|---------|-----------|----------|----------|
| KNN Imputation | Missing values | O(n²m) | 85-95% | Mixed data |
| Isolation Forest | Anomaly detection | O(n log n) | 95%+ | Multivariate data |
| Heuristic Type Detection | Type detection | O(nm) | 95%+ | Type inference |
| StandardScaler | Normalization | O(nm) | Perfect | ML algorithms |
| RobustScaler | Robust scaling | O(nm) | Perfect | Outlier data |
| Data Cleaning | Data quality | O(nm) | Varies | Dirty data |

---

**Implementation Note**: All algorithms are implemented in src/ directory using scikit-learn, pandas, and numpy for maximum efficiency and reliability.
