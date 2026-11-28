# Python_DWH_Superstore

# Superstore Sales Data Warehouse

## Project Overview

This project develops an end-to-end Sales Data Warehouse using six Superstore sales datasets from different time periods.

The objective is to consolidate data from multiple sources, standardize inconsistent schemas, implement a dimensional data model, and create a reliable analytical foundation for business reporting.

The project follows a layered data architecture:

**Source Data → ODS / Silver Layer → Gold Layer → Analytics**

### Technology Stack

- **Python** – Data preparation, transformation, and ETL
- **PostgreSQL** – Data storage and warehouse implementation
- **SQL** – Data transformation, dimensional modeling, and validation
- **Excel / CSV** – Source data formats
- **GitHub** – Project version control and documentation

---

## 1. Business Problem

Sales data is often maintained across multiple files and reporting periods. When data is stored in separate files with different structures, it becomes difficult to perform consistent analysis across the entire business.

The business requires a centralized data repository that provides a consistent view of sales, customers, products, geography, and shipping performance.

The key business objectives are:

- Consolidate sales data from multiple source datasets.
- Enable consistent analysis across different time periods.
- Support sales and profit analysis by product, customer, region, and shipping method.
- Improve data consistency and reliability.
- Establish a scalable foundation for future business intelligence and reporting.

The project addresses these requirements by building a structured data warehouse using a dimensional modeling approach.

---

## 2. Data Challenges

The six source datasets contained several data integration and quality challenges.

### Schema Inconsistency

The datasets did not share a completely consistent schema.

Examples included:

- Different column names for the same business attribute.
- Differences in capitalization and naming conventions.
- Fields available in some datasets but absent in others.
- Different geographic attribute names, such as `Province` and `State`.
- Different identifier availability across source files.

### Missing Attributes

Some datasets did not contain all the geographic or business identifiers available in other datasets.

Missing attributes were handled based on source availability rather than by inventing values.

### Data Quality

The profiling process examined:

- Missing values
- Duplicate records
- Data types
- Date ranges
- Distinct values
- Identifier uniqueness
- Schema differences

### Identifier Challenges

Identifiers such as `Order ID` and source `Row ID` required careful handling.

- An order can contain multiple product lines.
- Order identifiers are not unique at the order-line grain.
- Source row identifiers may repeat across different files.
- Source identifiers should not be used directly as warehouse primary keys.

These challenges were addressed through data standardization, source lineage tracking, and surrogate key-based dimensional modeling.

---

## 3. Data Ingestion

The project began with six Excel source datasets.

### Source Preparation

The source files were converted into CSV format to support consistent processing.

The original source files were retained separately from the prepared CSV files.

### Ingestion Process

The ingestion workflow involved:

1. Reading the prepared source files.
2. Identifying source-specific schema differences.
3. Standardizing column names.
4. Mapping source attributes to a common structure.
5. Loading the consolidated records into the PostgreSQL staging environment.

### Source Lineage

Source metadata was retained to support traceability.

Relevant lineage attributes include:

- Source file name
- Source row identifier, where available
- Batch or ingestion metadata, where implemented

This allows warehouse records to be traced back to their originating source data.

---

## 4. Warehouse Design

The warehouse was designed using a **Star Schema** to support analytical queries and reporting.

The architecture consists of an ODS / Silver Layer and a Gold Dimensional Layer.

### ODS / Silver Layer

The Silver Layer contains standardized and cleaned sales records.

Its purpose is to:

- Consolidate records from different source datasets.
- Standardize column names and data types.
- Handle missing and inconsistent values.
- Prepare a consistent dataset for dimensional loading.

### Gold Layer

The Gold Layer contains the fact and dimension tables used for analytical processing.

### Fact Table

#### `fact_sales`

The fact table stores sales transactions and measurable business values.

**Grain:** One row per order line — one product line within an order.

Measures include:

- Sales
- Quantity
- Discount
- Profit
- Shipping Cost, where available

The fact table uses a warehouse-generated surrogate key as its primary key.

It also contains foreign keys referencing the dimension tables.

### Dimension Tables

| Dimension | Description |
|---|---|
| `dim_customer` | Customer attributes and customer segmentation |
| `dim_product` | Product, category, and sub-category attributes |
| `dim_date` | Calendar attributes for date-based analysis |
| `dim_geography` | Country, state/province, city, region, and postal code |
| `dim_shipping` | Shipping mode attributes |
| `dim_order_priority` | Order priority attributes |

### Surrogate Keys

Warehouse-generated surrogate keys were used to establish relationships between fact and dimension tables.

This separates warehouse identifiers from source-system identifiers and supports consistent dimensional relationships.

### Role-Playing Date Dimension

The date dimension is referenced twice by the fact table:

- Order Date
- Ship Date

This supports analysis based on both order timing and shipping timing.

### Slowly Changing Dimensions

Type 2 Slowly Changing Dimensions (SCD Type 2) were incorporated for customer and product history as applicable.

This design supports the preservation of historical attribute versions when changes are identified.

---

## 5. ETL Implementation

The ETL process transforms the standardized Silver Layer data into the Gold dimensional warehouse.

### Extract

Data is extracted from the prepared source datasets and consolidated through the staging and Silver Layer process.

### Transform

Transformation activities include:

- Standardizing source column names.
- Aligning different source schemas.
- Converting data types.
- Handling missing values.
- Preparing dimension attributes.
- Resolving source identifiers.
- Applying dimensional loading logic.

### Dimension Loading

Dimension tables are populated before the fact table.

The dimension loading process includes:

1. Preparing dimension attributes.
2. Identifying natural keys.
3. Generating surrogate keys.
4. Handling unknown or unmatched dimension values.
5. Applying historical dimension logic where required.

### Fact Loading

The fact loading process includes:

1. Reading standardized sales records.
2. Resolving dimension surrogate keys.
3. Mapping order and ship dates to date keys.
4. Loading sales measures.
5. Retaining source lineage.
6. Establishing foreign key relationships.

The fact table is loaded at the order-line grain to preserve product-level sales information.

---

## 6. Validation

Validation was performed to ensure that the Gold Layer accurately represents the standardized Silver data.

### Data Quality Validation

The validation process included checks for:

- Missing values
- Duplicate records
- Data type consistency
- Dimension key uniqueness
- Natural key consistency
- SCD Type 2 historical records

### Referential Integrity

Fact table foreign keys were validated against their corresponding dimension tables.

This ensures that fact records reference valid dimension members.

### Reconciliation

Silver and Gold data were compared using relevant measures and record counts.

Validation measures included:

- Record counts
- Total sales
- Total profit
- Total quantity
- Foreign key matching
- Date key matching

Differences were investigated to ensure that data loading and transformation logic preserved the expected business data.

### Validation Results

| Validation | Result |
|---|---|
| Silver-to-Gold record reconciliation | Completed |
| Sales and profit reconciliation | Completed |
| Dimension key validation | Completed |
| Fact-to-dimension relationship validation | Completed |
| Date key validation | Completed |
| Source lineage validation | Completed |

*Insert exact record counts and reconciliation totals here if you want to publish quantitative validation evidence.*

---

## 7. Business Value

The completed warehouse provides a centralized and structured foundation for sales analysis.

### Improved Data Consistency

Data from multiple source datasets is standardized into a common structure.

### Consolidated Sales View

The warehouse enables analysis across multiple source periods without requiring analysts to manually combine individual files.

### Product Performance Analysis

The dimensional model supports analysis of sales and profit by:

- Product
- Category
- Sub-category

### Customer Analysis

Customer and segment dimensions support customer-level and segment-level sales analysis.

### Geographic Analysis

The geography dimension enables analysis across regions and available geographic attributes.

### Shipping Analysis

Shipping and order priority dimensions support the investigation of sales and profit across shipping methods and order priorities.

### Reliable Analytical Foundation

The dimensional model, surrogate keys, source lineage, and validation process provide a consistent foundation for SQL-based business analysis and future reporting.

---

## 8. Project Outcome

This project demonstrates the implementation of an end-to-end data warehousing workflow, including:

- Source data preparation
- Data profiling
- Data integration
- PostgreSQL warehouse setup
- ODS / Silver Layer implementation
- Star Schema design
- Dimension and fact table creation
- ETL implementation
- Data validation and reconciliation

The result is a consolidated Superstore Sales Data Warehouse designed to support reliable and scalable business analysis.

---

## 9. Future Improvements

Potential future enhancements include:

- Automating scheduled ETL execution.
- Implementing incremental data loading.
- Adding automated data quality checks.
- Improving ETL logging and monitoring.
- Adding new business dimensions and measures.
- Extending the warehouse with additional sales datasets.

---

## Author

**Project:** Superstore Sales Data Warehouse  
**Repository:** [Add GitHub repository URL]  
**Status:** Completed – Data Warehouse Implementation and Validation
