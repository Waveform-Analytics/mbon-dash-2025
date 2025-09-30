# Paper Structure: Acoustic Indices for Marine Community Assessment

**Working Title**: "Acoustic Indices for Marine Soundscape Assessment: A Transferable Approach to Biodiversity Monitoring"

---

## Core Research Question

**"Can acoustic indices assess marine community structure and biodiversity patterns across seasonal and spatial scales, extending beyond species-specific detection to community-level ecological assessment?"**

## Key Value Propositions

### For Marine Managers
- Assess community diversity/activity without species expertise
- Optimize monitoring resources using acoustic guidance
- Scale biodiversity assessment across regions
- Real-time ecosystem health indicators

### For Marine Scientists  
- Bridge gap between soundscape ecology and biodiversity science
- Provide mechanistic understanding through species-level validation
- Establish transferable framework for acoustic community assessment
- Move beyond species catalogs to ecosystem-level tools

---

## Paper Structure

### Abstract 
**Elements to include**:
- Problem: Marine biodiversity monitoring requires efficient, scalable approaches
- Solution: Acoustic indices can assess community patterns without species identification
- Methods: Community metrics, cross-station validation, probability surfaces
- Results: Successful community detection, transferable patterns, practical guidance system
- Impact: Scalable framework for marine biodiversity assessment

### 1. Introduction

#### 1.1 The Scalability Challenge in Marine Bioacoustics
- Traditional approaches require species-specific expertise
- Biodiversity assessment needs exceed taxonomic capacity
- Community-level patterns may be more transferable than species-specific patterns

#### 1.2 From Species Detection to Community Assessment
- Recent advances in marine acoustic indices show promise (Ferguson et al. 2023)
- Species-specific approaches limited by taxonomic expertise requirements
- Community-level patterns may provide more transferable ecological insights
- Need for robust statistical approaches addressing temporal autocorrelation (Alcocer et al. 2022)

#### 1.3 Study Objectives
1. **Extend Ferguson et al.'s approach** from species-specific to community-level assessment
2. **Validate** community metrics against species-level ground truth data
3. **Test** temporal transferability across seasonal and diel cycles
4. **Assess** spatial transferability across stations within connected estuarine system

### 2. Methods

#### 2.1 Study System and Data Collection
- **Location**: May River, South Carolina (3 stations: 9M, 14M, 37M)
- **Temporal scope**: 2021 full year, 2-hour resolution
- **Data streams**: 
  - Acoustic indices (50-60 indices → reduced to ~18)
  - Manual fish detections (7 species, 0-3 intensity scale)
  - Environmental variables (temperature, depth, SPL)

#### 2.2 Community-Level Metrics Development
- **Core community metrics** (extending Ferguson et al.'s species-specific approach):
  - Total fish activity (sum across all species)
  - Number of active species (community richness)
  - Shannon diversity of calling activity: H' = -Σ(pi × ln(pi))
  - Evenness of species participation: J' = H'/ln(S)
  - Maximum species activity (dominance measure)

#### 2.3 Acoustic Index Selection and Characterization
- **Following Ferguson et al.'s approach**: Correlation-based selection of ~18 non-redundant indices
- **Community relevance**: Focus on indices that capture community-level patterns
- **Validation**: Bootstrap correlation analysis (1,000 iterations) for robust confidence intervals

#### 2.4 Statistical Analysis Framework (following Ferguson et al. 2023)

**Core Approach: Generalized Linear Mixed-Effects Models (GLMMs)**

1. **Model Structure**:
   ```
   Community_Metric ~ Acoustic_Indices + (1|Station) + (1|Month) + (1|Hour)
   ```
   - **Fixed effects**: Acoustic indices
   - **Random effects**: Station (spatial), Month (seasonal), Hour (diel)
   - **Extended temporal structure**: Addresses full annual cycle (vs Ferguson's monthly samples)

2. **Bootstrap Correlation Analysis**:
   - 1,000 bootstrap iterations for confidence intervals
   - Accounts for temporal dependence following Ferguson et al.
   - Spearman correlations for non-normal distributions

3. **Species-Level Validation**:
   - Individual species models to understand community patterns
   - Mechanistic interpretation of community-level results

#### 2.5 Temporal and Spatial Transferability Assessment
- **Temporal transferability**: Model performance across seasonal and diel cycles
- **Spatial transferability**: Cross-station validation within estuarine system
- **Comparison**: Community-level vs species-specific transferability
- **Statistical validation**: Leave-one-station-out cross-validation

### 3. Results

#### 3.1 Community-Level Acoustic Relationships
- **Key finding**: Community metrics show stronger correlations with acoustic indices than individual species
- **Statistical support**: Bootstrap confidence intervals demonstrate robust relationships
- **Best-performing indices**: [H, NDSI, ACI - following Ferguson et al.'s findings]

#### 3.2 Species-Level Mechanisms (Validation)
- **Understanding**: Which species drive community-level acoustic patterns
- **Mechanisms**: How different biological activities contribute to acoustic indices
- **Validation**: Species-level analysis confirms community-level interpretations

#### 3.3 Temporal and Spatial Transferability
- **Seasonal patterns**: GLMM random effects successfully capture seasonal variation
- **Diel patterns**: Hour random effects account for daily activity cycles
- **Cross-station performance**: Community models transfer better than species-specific models
- **Statistical validation**: Cross-validation confirms robust transferability

### 4. Discussion

#### 4.1 Extending Acoustic Indices to Community Assessment
- **Building on Ferguson et al.**: From species detection to community patterns
- **Methodological advance**: Robust statistical framework addressing temporal autocorrelation
- **Community advantages**: Higher transferability and broader applicability

#### 4.2 Temporal and Spatial Scale Considerations
- **Extended temporal modeling**: Full annual cycle vs Ferguson's monthly samples
- **Hierarchical random effects**: Station, seasonal, and diel variation
- **Within-system transferability**: Success across connected estuarine stations
- **Methodological robustness**: Addresses Alcocer et al.'s pseudoreplication concerns

#### 4.3 Practical Applications for Marine Management
- **Biodiversity monitoring**: Continuous community assessment
- **Resource optimization**: Guidance systems for efficient monitoring
- **Early warning systems**: Detection of community changes

#### 4.4 Integration with Existing Monitoring Programs
- **Complement to traditional surveys**: Not replacement but enhancement
- **Data integration**: Combining acoustic and visual/capture methods
- **Long-term monitoring**: Establishing acoustic biodiversity baselines

#### 4.5 Future Directions
- **Cross-ecosystem validation**: Testing in other marine systems (building on Ferguson's Pacific work)
- **Enhanced temporal modeling**: Incorporating environmental drivers and climate effects
- **Functional community metrics**: Moving beyond taxonomic to trait-based community assessment
- **Real-time applications**: Operational deployment for continuous community monitoring

### 5. Conclusions

**Key Messages**:
1. **Community-level acoustic assessment extends Ferguson et al.'s species-specific approach** to broader ecological patterns
2. **Robust statistical framework addresses temporal autocorrelation** across full annual cycles
3. **Community metrics show higher transferability** than species-specific relationships
4. **GLMM approach with hierarchical random effects** successfully handles complex temporal structure
5. **Framework provides methodologically sound foundation** for community-level acoustic monitoring

---

## Supporting Materials

### Main Figures (6-8 total)

#### Figure 1: Study System and Data Overview
- **Panel A**: Map of May River study sites with community composition differences
- **Panel B**: Data temporal coverage and resolution across all streams
- **Panel C**: Community metrics definitions and distributions

#### Figure 2: Community-Level Acoustic Relationships
- **Panel A**: Bootstrap correlation results between acoustic indices and community metrics
- **Panel B**: GLMM model performance and confidence intervals
- **Panel C**: Comparison of community vs species-specific correlation strengths

#### Figure 3: Species-Level Validation and Mechanisms
- **Panel A**: Heatmap of species-specific vs community-level correlations
- **Panel B**: Which species drive community-acoustic relationships
- **Panel C**: Mechanistic interpretation of key acoustic indices

#### Figure 4: Temporal and Spatial Transferability
- **Panel A**: GLMM random effects structure and variance partitioning
- **Panel B**: Cross-station validation performance
- **Panel C**: Seasonal and diel patterns in community-acoustic relationships

#### Figure 5: Methodological Framework and Validation
- **Panel A**: Comparison with Ferguson et al.'s approach (species vs community level)
- **Panel B**: Statistical validation results (bootstrap distributions, model diagnostics)
- **Panel C**: Framework for applying community-level approach to new systems

### Supplementary Materials

#### Supplementary Tables
- **S1**: Complete acoustic index descriptions and community correlations
- **S2**: Species-specific correlation matrices across all indices
- **S3**: Cross-station model performance detailed results
- **S4**: Community metrics calculations and statistical properties
- **S5**: Enhanced community structure metrics: Shannon diversity, evenness, temporal niche overlap
- **S6**: Community stability and persistence metrics across stations and seasons

#### Supplementary Figures  
- **S1**: Complete correlation matrices (acoustic indices vs community metrics)
- **S2**: Temporal decomposition of community patterns
- **S3**: Feature importance rankings across different methods
- **S4**: Model validation and cross-validation performance details
- **S5**: Detailed 2D probability surface validation results

---

## Target Journals

### Primary Target: **Ecological Applications**
- **Rationale**: Applied ecology focus, manager audience, methodological innovation
- **Fit**: Community assessment tools for practical biodiversity monitoring

### Secondary Options:
- **Marine Ecology Progress Series**: Marine focus, broad readership
- **Methods in Ecology and Evolution**: Methodological innovation emphasis  
- **Conservation Biology**: Applied conservation tools angle

### Considerations:
- **Audience**: Mix of marine ecologists, conservation practitioners, monitoring managers
- **Impact**: Broad applicability across marine monitoring programs
- **Innovation**: Novel community assessment approach with practical applications

---

## Timeline and Next Steps

### Immediate (1-2 weeks)
- [ ] Finalize community metrics calculations (including enhanced structure metrics)
- [ ] Calculate Shannon diversity, evenness, and temporal niche partitioning measures
- [ ] Complete cross-station transferability analysis
- [ ] Generate main figures for community patterns

### Short-term (1-2 months)  
- [ ] Draft introduction and methods sections
- [ ] Complete statistical analysis and validation
- [ ] Prepare supplementary materials

### Medium-term (2-3 months)
- [ ] Complete first draft
- [ ] Internal review and revision
- [ ] Prepare submission materials

---

## Key Messages for Different Audiences

### For Reviewers/Scientists
- "We demonstrate a paradigm shift from species-specific to community-level acoustic assessment"
- "Species-level validation provides mechanistic understanding and builds confidence"
- "Cross-station transferability shows broader applicability beyond single sites"

### For Managers/Practitioners  
- "Assess marine community biodiversity without requiring species expertise"
- "Optimize monitoring resources using acoustic guidance systems"
- "Scale biodiversity assessment across regions with adaptive framework"

### For Funding Agencies
- "Addresses critical need for scalable marine biodiversity monitoring"
- "Provides cost-effective tools for ecosystem assessment"
- "Enables adaptive management through continuous community monitoring"

---

## Success Metrics

### Publication Success
- [ ] Acceptance in target journal within 6 months
- [ ] Positive reviewer feedback on novel approach
- [ ] Citation by marine monitoring programs

### Scientific Impact
- [ ] Framework adopted by other research groups
- [ ] Integration into existing monitoring protocols
- [ ] Follow-up studies in different marine ecosystems

### Practical Impact
- [ ] Implementation by marine management agencies
- [ ] Integration into adaptive monitoring programs
- [ ] Cost savings demonstrated in operational monitoring

---

*This paper structure positions the work to address the core question your colleagues keep asking while building on your existing strong analysis foundation. The community focus makes it broadly applicable while the species-level validation provides the mechanistic understanding that builds scientific confidence.*
