#!/usr/bin/env python3
"""
icp_master_processor.py

Single-file production-grade ICP processor with rejected categories folder support.
"""

from __future__ import annotations
import argparse
import json
import logging
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import pandas as pd

# Optional tqdm
try:
    from tqdm import tqdm  # type: ignore
    _HAS_TQDM = True
except Exception:
    def tqdm(x, **kwargs):
        return x
    _HAS_TQDM = False

# Optional YAML support
try:
    import yaml  # type: ignore
    _HAS_YAML = True
except Exception:
    _HAS_YAML = False

# -----------------------
# Default configuration
# -----------------------
DEFAULT_CONFIG: Dict[str, Any] = {
    "data_paths": {
        "input": "cleaned",
        "output": "Output",
        "rejected": "Output/Rejected",
        "approved": "Output/Matched_ICP",
        "summary": "Output/Summary"
    },
    "matching": {
        "use_contains_matching": True
    },
    "processing": {
        "chunksize": 50000,
        "append_mode": True,
        "skip_already_processed_files": False
    },
    "categories": [
        "LMS",
        "CMMS",
        "FSM", 
        "HR",
    ]
}

# -----------------------
# Logging
# -----------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ICP")

# -----------------------
# Country normalization
# -----------------------
def normalize_country_region(country: Any) -> str:
    if country is None:
        return ""
    c = str(country).strip().lower()

    if ('united states' in c or
        'u.s. virgin islands' in c or 'us virgin islands' in c or
        ('virgin islands' in c and 'british' not in c) or
        c in ['us', 'u.s.', 'usa']):
        return 'United States'

    if ('united kingdom' in c or c in ['uk', 'gb'] or
        'british virgin islands' in c or 'british indian ocean territory' in c):
        return 'United Kingdom'

    if ('denmark' in c or 'germany' in c):
        return 'EU'

    if ('canada' in c or c in ['ca']):
        return 'Canada'

    return c

# -----------------------
# ICP definitions builder
# -----------------------
def parse_titles_list(titles: List[str]) -> Set[str]:
    parsed: Set[str] = set()
    for t in titles:
        parts = re.split(r'[\/,]+', t)
        for p in parts:
            p_clean = p.strip().lower()
            if p_clean:
                parsed.add(p_clean)
        parsed.add(t.strip().lower())
    return parsed

def build_icp_configurations() -> Dict[str, Dict[str, Any]]:
    icp: Dict[str, Dict[str, Any]] = {
        "CMMS": {
            "regions": ["United States", "Canada", "United Kingdom"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Maintenance Manager", "Maintenance Supervisor", "Inventory Manager", "Reliability Engineer",
                    "Facilities Manager", "Facilities Supervisor", "Engineering Manager", "Fleet Manager",
                    "Shop Manager", "Operation Manager", "External Contractor", "Condition Monitoring Engineer",
                    "Lean Champion", "Plant Manager", "Plant Supervisor", "Shift Manager", "Shift Supervisor",
                    "Technician", "Planner", "Scheduler", "MRO Manager", "Process Engineer", "Spare Parts Manager",
                    "Maintenance Planner", "Maintenance Scheduler", "Equipment Manager", "Asset Manager",
                    "Reliability Manager", "Maintenance Engineer", "Facility Manager", "Plant Engineer"
                ]),
                "tier2": parse_titles_list([
                    "Head of Engineering", "Production Manager", "VP of Operations", "Director of Operations",
                    "Procurement Specialist", "Information Technology Manager", "Warehouse Manager",
                    "Head of Maintenance", "Director of Plant Operations", "IT Operations Lead",
                    "Integration Lead", "Quality Manager", "ERP Manager", "IT Manager",
                    "Operations Director", "VP Operations", "Maintenance Director", "Engineering Director",
                    "Operations Manager", "Supply Chain Manager", "Logistics Manager",
                    "Vice President of Operations", "Vice President Operations", "Manager Operations",
                    "Operations Vice President"
                ]),
                "tier3": parse_titles_list([
                    "Chief Operations Officer", "COO", "Chief Integrations Officer", "CIO",
                    "Head of Manufacturing", "Chief Finance Officer", "CFO", "Chief Executive Officer", 
                    "CEO", "Owner", "Head of Digital Transformation", "Chief Operating Officer",
                    "Plant Director", "Manufacturing Director", "Director Plant", "Director Manufacturing"
                ])
            }
        },
        "FSM": {
            "regions": ["United States", "United Kingdom"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Service Manager", "Service Operations", "Director of Field Service", "Field Service Manager",
                    "Operations Manager", "Field Operations Manager", "Service Delivery Manager", 
                    "Sales Operations Manager", "Marketing Manager", "Dispatch Manager", "Workforce Manager",
                    "Maintenance Manager", "Field Services Coordinator", "Fleet Manager", "Project Manager",
                    "Customer Service Manager", "Technician Supervisor", "VP of Operations", "Director of Operations",
                    "Chief Operating Officer", "COO", "VP Operations", "Regional Manager", "Area Manager", 
                    "General Manager", "Branch Manager", "Procurement Manager", "Service Manager",
                    "Field Technician Manager", "Mobile Workforce Manager", "Service Coordinator", "Manager Operations",
                    "Vice President of Operations", "Vice President Operations", "Operations Vice President"
                ])
            }
        },
        "HR": {
            "regions": ["United States", "Canada", "United Kingdom", "Ireland", "Germany"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Chief Human Resources Officer", "CHRO", "VP of Human Resources", "Director of Human Resources",
                    "HR Manager", "Head of HR", "HR Director", "People Operations Manager", 
                    "People & Culture Manager", "Head of People & Culture", "Director People & Culture",
                    "Talent Acquisition Manager", "HRIS Manager", "HR Operations Manager", "HR Business Partner Sernior",
                    "VP Human Resources", "Head of People and Culture", "People and Culture",
                    "Human Resources Manager", "Human Resources Director", "Talent Manager",
                    "Employee Experience Manager", "Manager HR", "Director HR", "Director Human Resources",
                    "Vice President Human Resources", "Vice President of Human Resources", "Director People and Culture",
                    "HR Business Partner Lead"
                ]),
                "tier2": parse_titles_list([
                    "HR Business Partner", "HRBP", "People Development Manager", "Employee Experience Manager",
                    "Organizational Development Manager", "Compensation & Benefits Manager", 
                    "Performance & Engagement Manager", "HRIS Analyst", "HRIS Specialist", 
                    "Senior Recruiter", "Lead Recruiter", "Talent Acquisition Partner",
                    "Recruitment Manager", "Human Resource Business Partner",
                    "Human Resource Generalist"
                ]),
                "tier3": parse_titles_list([
                    "Chief People Officer", "Chief Operating Officer", "COO", "Director of Operations",
                    "VP of People Operations", "VP of Talent Management", "HR Coordinator", "HR Generalist",
                    "Office Manager", "Director Operations", "VP People Operations", "VP Talent Management",
                    "HR Assistant", "People Operations Coordinator", "HR Specialist", "Human Resources Generalist",
                    "Human Resources Specialist"
                ])
            }
        },
        "ATS": {
            "regions": ["United States"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Chief Human Resources Officer", "CHRO", "VP of Human Resources", "Director of Human Resources",
                    "HR Manager", "Head of HR", "HR Director", "Talent Acquisition Manager", "HR Business Partner",
                    "Recruitment Manager", "Head of Talent", "Staffing Manager", "Talent Sourcing Manager",
                    "Workforce Manager", "Headhunter", "VP Human Resources", "Director Human Resources", 
                    "Director HR", "Recruiting Manager", "Talent Manager", "Recruitment Director",
                    "Talent Acquisition Director", "Staffing Director", "Vice President Human Resources",
                    "Vice President of Human Resources", "Human Resources Vice President"
                ])
            }
        },
        "PM": {
            "regions": ["United States", "Canada"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Project Manager", "PMO Manager", "Scrum Master", "Director of Project Management", 
                    "Head of Projects", "Vice President of Project Management", "Chief Project Officer", 
                    "CPO", "Director Project Management", "Program Manager", "Project Director",
                    "Project Lead", "Project Coordinator", "Delivery Manager", "Project Management Director",
                     "Project Executive"
                ]),
                "tier2": parse_titles_list([
                    "CEO", "COO", "CTO", "Chief Executive Officer", "Chief Operating Officer",
                    "Chief Operations Officer", "Chief Technology Officer"
                ])
            }
        },
        "CRM": {
            "regions": ["United States"],
            "tiers": {
                "tier1": parse_titles_list([
                    "CRM Manager", "Head of Sales", "VP of Sales", "Sales Director", "Sales Operations Manager",
                    "Sales Enablement Manager", "Head of Business Development", "VP of Business Development",
                    "Head of Customer Experience", "Director of Customer Success", "Customer Success Manager",
                    "Head of Marketing", "VP of Marketing", "Marketing Director", "VP of Growth", 
                    "Growth Marketing Manager", "Head of Revenue Operations", "Director of Revenue Operations",
                    "Chief Revenue Officer", "CRO", "Relationship Manager", "Key Account Manager",
                    "Business Development Manager", "Client Services Director", "Regional Sales Manager",
                    "Account Manager", "Sales Manager", "Customer Relationship Manager"
                ]),
                "tier2": parse_titles_list([
                    "Chief Sales Officer", "CSO", "Chief Marketing Officer", "CMO", "Chief Customer Officer", 
                    "CCO", "Digital Transformation Manager", "VP of Digital Strategy", "Head of Digital Marketing", 
                    "IT Director", "IT Manager", "Director of Technology", "Director of Product",
                    "Chief Commercial Officer", "Director of Client Relations", "Director of Member Services", 
                    "VP of Operations", "Director of Sales & Marketing", "Commercial Director"
                ]),
                "tier3": parse_titles_list([
                    "Marketing Automation Specialist", "CRM Administrator", "Salesforce Administrator", 
                    "Business Analyst", "Data Analyst", "Customer Support Manager", "Operations Manager",
                    "Product Marketing Manager", "Sales Coordinator", "Customer Service Lead", 
                    "Sales Support Analyst", "CRM Analyst", "Sales Operations Analyst"
                ])
            }
        },
        "LMS": {
            "regions": ["United States", "Canada", "United Kingdom"],
            "tiers": {
                "tier1": parse_titles_list([
                    "HR Manager", "HR Director", "Training Manager", "Learning & Development Manager",
                    "Learning & Development Assistant", "Director of Online Learning", 
                    "Learning & Development Director", "E-learning Director", "E-learning Manager",
                    "Instructional Technology Specialist", "Learning Technology Specialist",
                    "Instructional Designer", "Training Coordinator", "Director Training",
                    "Talent Development Specialist", "Corporate Trainer", "IT Director",
                    "Chief Learning Officer", "CLO", "VP Learning & Development",
                    "Organizational Development Director", "Organizational Development Head",
                    "Organizational Development Manager", "Learning and Development",
                    "Learning & Development", "Human Resources Manager", "Human Resources Director",
                    "Information Technology Director", "Manager HR", "Manager Human Resources",
                    "Training Director", "Development Manager", "L&D Manager", "Learning Manager",
                    "Training and Development Manager", "Employee Development Manager",
                    "Talent Development Manager", "Skills Development Manager",
                    "Corporate Training Manager", "Online Learning Manager",
                    "Digital Learning Manager", "Learning Solutions Manager", "Director Human Resources",
                    "Director HR", "Manager of Human Resources", "Human Resources", "Human Resource"
                ]),
                "tier2": parse_titles_list([
                    "Head of People & Culture", "Director People & Culture", "People Development Lead",
                    "Head of Talent & Culture", "VP of Human Resources", "VP Human Resources",
                    "Chief Human Resources Officer", "CHRO", "IT Manager", "Information Technology Manager",
                    "HR Business Partner", "Talent Manager", "People Manager",
                    "Employee Experience Manager", "HR Operations Manager", "Sales"
                ]),
                "tier3": parse_titles_list([
                    "HR Business Partner", "HRBP", "Chief Operating Officer", "COO", "Director of Operations",
                    "Organizational Development Manager", "Chief People Officer", "VP of People", 
                    "VP of Talent Management", "Human Resources Business Partner", "HR Generalist",
                    "Training Coordinator", "Learning Coordinator", "Development Coordinator"
                ])
            }
        },
        "Medical": {
            "regions": ["United States"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Medical Director", "Chief Medical Officer", "Practice Manager", "Clinical Director",
                    "Healthcare Administrator", "Medical Manager", "Clinic Manager", "Hospital Administrator",
                    "Healthcare Manager", "Medical Practice Manager", "Clinical Manager"
                ])
            }
        },
        "Legal": {
            "regions": ["United States"],
            "tiers": {
                "tier1": parse_titles_list([
                    "Senior Partner", "Managing Partner", "Associate Attorney", "Paralegal",
                    "Legal Operations Manager", "Office Manager", "Compliance Officer", 
                    "Legal Administrator", "Law Firm Manager", "Legal Manager",
                    "General Counsel", "Corporate Counsel", "Legal Director"
                ])
            }
        }
    }
    return icp

# -----------------------
# Matching helpers
# -----------------------
def normalize_text(text: Any) -> str:
    if pd.isna(text) or text is None:
        return ""
    return str(text).strip().lower()

# -----------------------
# Data class for results
# -----------------------
@dataclass
class ProcessResult:
    filename: str
    total_records: int
    approved_count: int
    rejected_count: int
    category_breakdown: Dict[str, Dict[str, int]]

# -----------------------
# Core Processor
# -----------------------
class EnhancedICPProcessor:
    def __init__(self, config: Dict[str, Any]):
        merged = dict(DEFAULT_CONFIG)
        merged.update(config or {})
        self.config = merged

        self.paths = self.config["data_paths"]
        self.proc_cfg = self.config["processing"]
        self.requested_categories = set(self.config.get("categories", []))

        # prepare output paths
        self.base_output = Path(self.paths["output"])
        self.approved_path = Path(self.paths["approved"])
        self.rejected_path = Path(self.paths["rejected"])
        self.rejected_categories_path = self.base_output / "Rejected_Categories"  # New folder for rejected categories
        self.summary_path = Path(self.paths["summary"])

        for p in [self.base_output, self.approved_path, self.rejected_path, 
                 self.rejected_categories_path, self.summary_path]:
            p.mkdir(parents=True, exist_ok=True)

        # ICP configs
        all_icp = build_icp_configurations()
        if self.requested_categories:
            self.icp_configs = {k: v for k, v in all_icp.items() if k in self.requested_categories}
        else:
            self.icp_configs = all_icp

        self.chunksize = int(self.proc_cfg.get("chunksize", 50000))
        self.append_mode = bool(self.proc_cfg.get("append_mode", True))
        self.skip_processed = bool(self.proc_cfg.get("skip_already_processed_files", False))

        logger.info("Processor initialized. TQDM: %s", _HAS_TQDM)
        logger.info("Loaded categories: %s", list(self.icp_configs.keys()))
        logger.info("Using SIMPLE CONTAINS-ONLY matching")

        # Buffers for summaries
        self._summary_buffer: List[Dict[str, Any]] = []
        self.file_level_summaries: List[Dict[str, Any]] = []

    def _matches_country(self, record_country: Any, allowed_regions: List[str]) -> bool:
        if not record_country:
            return False

        record_country_str = str(record_country).strip()
        mapped_region = normalize_country_region(record_country_str)
        return mapped_region in allowed_regions

    def _matches_title(self, title: Any, icp_titles: Set[str]) -> Tuple[bool, str]:
        """SIMPLE CONTAINS-ONLY matching"""
        target = normalize_text(title)
        if not target:
            return False, ""

        # Check if any ICP title is contained in the target title
        for icp in icp_titles:
            if icp in target:
                return True, "contains"

        return False, ""

    def _process_chunk(
        self,
        chunk: pd.DataFrame,
        filename: str,
        allowed_categories: Optional[List[str]] = None
    ) -> Tuple[int, int, int, Dict[str, Dict[str, int]]]:
    
        total = len(chunk)
        approved_count = 0
        rejected_count = 0
    
        # ✅ Restrict categories to allowed ones only
        categories_to_use = allowed_categories or list(self.icp_configs.keys())
        category_tier_counts = {cat: defaultdict(int) for cat in categories_to_use}
    
        chunk = chunk.copy().fillna("")
        cols = list(chunk.columns)
        col_idx = {c: i for i, c in enumerate(cols)}
    
        rows_iter = chunk.itertuples(index=False, name=None)
        if _HAS_TQDM:
            rows_iter = tqdm(list(chunk.itertuples(index=False, name=None)), desc=f"{filename}", unit="rows")
    
        approved_by_category: Dict[str, List[Dict[str, Any]]] = {cat: [] for cat in categories_to_use}
        rejected_by_category: Dict[str, List[Dict[str, Any]]] = {cat: [] for cat in categories_to_use}
        rejected_rows: List[Dict[str, Any]] = []
    
        for row in rows_iter:
            rec = {col: row[idx] for col, idx in col_idx.items()}
            source_file_name = filename
    
            # Resource detection
            resource_val = ""
            for key in ["Resource", "resource", "RESOURCE"]:
                if key in rec and rec.get(key) not in [None, ""]:
                    resource_val = rec.get(key)
                    break
    
            matched_any = False
            matched_category = None
    
            # ✅ Only process the allowed categories
            for category in categories_to_use:
                cfg = self.icp_configs[category]
    
                # Country matching
                if not self._matches_country(rec.get("country", ""), cfg.get("regions", [])):
                    continue
    
                # Title matching
                for tier_name, titles in cfg["tiers"].items():
                    ok, match_type = self._matches_title(rec.get("title", ""), titles)
                    if ok:
                        matched_any = True
                        matched_category = category
                        approved_count += 1
    
                        rec_copy = rec.copy()
                        rec_copy["icp_category"] = category
                        rec_copy["icp_tier"] = tier_name
                        rec_copy["match_type"] = match_type
                        rec_copy["Source File Name"] = source_file_name
                        rec_copy["Resource"] = resource_val
                        rec_copy["normalized_region"] = normalize_country_region(rec.get("country", ""))
    
                        approved_by_category[category].append(rec_copy)
                        self._summary_buffer.append({
                            "icp_category": category,
                            "icp_tier": tier_name,
                            "country": rec_copy["normalized_region"],
                            "title": normalize_text(rec.get("title", "")),
                            "Source File Name": source_file_name,
                            "Resource": resource_val
                        })
                        category_tier_counts[category][tier_name] += 1
    
                        # ✅ break out of both loops after first match
                        break
                if matched_any:
                    break
    
            # No category match - STORE REJECTED BY CATEGORY
            if not matched_any:
                rejected_count += 1
                rec_copy = rec.copy()
                rec_copy["Source File Name"] = source_file_name
                rec_copy["Resource"] = resource_val
                rec_copy["normalized_region"] = normalize_country_region(rec.get("country", ""))
                rec_copy["intended_category"] = allowed_categories[0] if allowed_categories and len(allowed_categories) == 1 else ""
                rejected_rows.append(rec_copy)
                
                # Add to rejected by category if we have a specific category
                if allowed_categories and len(allowed_categories) == 1:
                    intended_category = allowed_categories[0]
                    rejected_by_category[intended_category].append(rec_copy)
    
        # ✅ Write approved records for this category only
        for cat, recs in approved_by_category.items():
            if not recs:
                continue
            out_dir = self.approved_path / cat
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / f"{filename}_{cat}_approved.csv"
            df_out = pd.DataFrame(recs)
            if out_file.exists() and self.append_mode:
                df_out.to_csv(out_file, mode='a', header=False, index=False)
            else:
                df_out.to_csv(out_file, mode='w', header=True, index=False)

        # ✅ Write rejected records by category (NEW)
        for cat, recs in rejected_by_category.items():
            if not recs:
                continue
            out_dir = self.rejected_categories_path / cat
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / f"{filename}_{cat}_rejected.csv"
            df_out = pd.DataFrame(recs)
            if out_file.exists() and self.append_mode:
                df_out.to_csv(out_file, mode='a', header=False, index=False)
            else:
                df_out.to_csv(out_file, mode='w', header=True, index=False)
    
        # ✅ Write rejected records (single combined file)
        if rejected_rows:
            rej_file = self.rejected_path / f"{filename}_rejected.csv"
            df_rej = pd.DataFrame(rejected_rows)
            if rej_file.exists() and self.append_mode:
                df_rej.to_csv(rej_file, mode='a', header=False, index=False)
            else:
                df_rej.to_csv(rej_file, mode='w', header=True, index=False)
    
        return total, approved_count, rejected_count, {k: dict(v) for k, v in category_tier_counts.items()}

    def process_file(self, file_path: str, allowed_categories: Optional[List[str]] = None) -> ProcessResult:
        file_path = Path(file_path)
        filename = file_path.name
        logger.info("Processing file: %s", filename)
    
        try:
            reader = pd.read_csv(file_path, dtype=str, chunksize=self.chunksize)
        except Exception as e:
            logger.error("Failed to open CSV %s: %s", file_path, e)
            return ProcessResult(filename, 0, 0, 0, {})
    
        if self.skip_processed:
            already = False
            for cat in self.icp_configs.keys():
                if (self.approved_path / cat / f"{filename}_{cat}_approved.csv").exists():
                    already = True
                    break
            if already:
                logger.info("Skipping %s because outputs already exist.", filename)
                return ProcessResult(filename, 0, 0, 0, {})
    
        total_records = 0
        total_approved = 0
        total_rejected = 0
    
        # ✅ Restrict category counts to allowed ones only
        cats_to_use = allowed_categories or list(self.icp_configs.keys())
        file_category_counts = {cat: defaultdict(int) for cat in cats_to_use}
    
        chunk_index = 0
        for chunk in reader:
            chunk_index += 1
    
            # Standardize column names
            chunk.rename(columns={
                "Title": "title",
                "Country": "country",
                "Resource": "resource",
                "Source File Name": "source_file_name"
            }, inplace=True)
    
            # ✅ Pass down allowed categories
            total, approved_c, rejected_c, cat_counts = self._process_chunk(chunk, filename, allowed_categories=allowed_categories)
    
            total_records += total
            total_approved += approved_c
            total_rejected += rejected_c
    
            for cat, d in cat_counts.items():
                for tier, cnt in d.items():
                    file_category_counts.setdefault(cat, defaultdict(int))
                    file_category_counts[cat][tier] += cnt
    
            logger.info("Processed chunk %d for %s — rows=%d approved=%d rejected=%d",
                        chunk_index, filename, total, approved_c, rejected_c)
    
        file_summary = {
            "filename": filename,
            "total_records": total_records,
            "approved_count": total_approved,
            "rejected_count": total_rejected,
            "approval_rate": (total_approved / total_records) if total_records else 0,
            "category_breakdown": {k: dict(v) for k, v in file_category_counts.items()}
        }
    
        self.file_level_summaries.append(file_summary)
        logger.info("Finished file: %s total=%d approved=%d rejected=%d",
                    filename, total_records, total_approved, total_rejected)
    
        return ProcessResult(filename, total_records, total_approved, total_rejected,
                             {k: dict(v) for k, v in file_category_counts.items()})

    def process_directory(self, input_dir: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        input_path = Path(input_dir)
        if not input_path.exists():
            logger.error("Input path does not exist: %s", input_dir)
            return [], []
    
        csv_files = sorted(list(input_path.glob("*.csv")))
        if not csv_files:
            logger.warning("No CSV files found in %s", input_dir)
            return [], []
    
        if _HAS_TQDM:
            csv_iter = tqdm(csv_files, desc="Processing Files", unit="file")
        else:
            csv_iter = csv_files
    
        summary_data: List[Dict[str, Any]] = []
        detailed_breakdown: List[Dict[str, Any]] = []
    
        for csv_file in csv_iter:
            file_upper = csv_file.name.upper()
    
            # ✅ Detect category from filename
            matched_category = None
            for category in self.icp_configs.keys():
                if category.upper() in file_upper:
                    matched_category = category
                    break
    
            if not matched_category:
                logger.warning(f"⚠️ Skipping {csv_file.name}: no matching category found in filename")
                continue
    
            # ✅ If user restricted categories, respect that
            if self.requested_categories and matched_category.upper() not in [c.upper() for c in self.requested_categories]:
                logger.info(f"Skipping {csv_file.name}: not in requested categories {self.requested_categories}")
                continue
    
            logger.info(f"Processing {csv_file.name} for category: {matched_category}")
            res = self.process_file(str(csv_file), allowed_categories=[matched_category])
    
            # ✅ Summaries
            summary_data.append({
                "filename": res.filename,
                "category": matched_category,
                "total_records": res.total_records,
                "approved_count": res.approved_count,
                "rejected_count": res.rejected_count,
                "approval_rate": (res.approved_count / res.total_records) if res.total_records else 0,
                "category_breakdown": res.category_breakdown
            })
    
            # ✅ Tier breakdown
            for cat, tier_counts in res.category_breakdown.items():
                for tier, count in tier_counts.items():
                    if count > 0:
                        detailed_breakdown.append({
                            "filename": res.filename,
                            "category": cat,
                            "tier": tier,
                            "count": count
                        })
    
        # ✅ Generate overall summary at the end
        self._generate_focused_summary()
    
        return summary_data, detailed_breakdown    

    def _generate_rejected_summary(self):
        """Generate rejected summary without tiers with sample_titles"""
        self.summary_path.mkdir(parents=True, exist_ok=True)
        
        # Read all rejected files
        rejected_files = list(self.rejected_path.glob("*_rejected.csv"))
        
        if not rejected_files:
            # Create empty rejected summary
            pd.DataFrame([], columns=[
                "country", "unique_titles", "total_contacts", 
                "sample_source_files", "sample_resources", "sample_titles"
            ]).to_csv(self.summary_path / "rejected_titles_by_region.csv", index=False)
            logger.warning("No rejected records found. Empty rejected summary created.")
            return
        
        # Process all rejected files
        rejected_data = []
        for rej_file in rejected_files:
            try:
                df = pd.read_csv(rej_file, dtype=str).fillna("")
                rejected_data.append(df)
            except Exception as e:
                logger.error("Error reading rejected file %s: %s", rej_file, e)
        
        if not rejected_data:
            return
            
        rejected_df = pd.concat(rejected_data, ignore_index=True)
        
        # Ensure country column is normalized
        if "normalized_region" in rejected_df.columns:
            rejected_df["country"] = rejected_df["normalized_region"]
        else:
            rejected_df["country"] = rejected_df.get("country", "").fillna("").apply(normalize_country_region)
        
        # Group by country for rejected summary
        grouped = rejected_df.groupby("country")
        rows = []
        
        for country, group in grouped:
            unique_titles = group["title"].nunique()
            total_contacts = len(group)
            sources = ", ".join(sorted(set(group["Source File Name"].astype(str).tolist()))[:5])
            resources = ", ".join(sorted(set(group["Resource"].astype(str).tolist()))[:5])
            sample_titles = ", ".join(sorted(set(group["title"].astype(str).tolist()))[:10])
            
            rows.append({
                "country": country,
                "unique_titles": unique_titles,
                "total_contacts": total_contacts,
                "sample_source_files": sources,
                "sample_resources": resources,
                "sample_titles": sample_titles
            })
        
        # Sort by total_contacts descending
        result_df = pd.DataFrame(rows).sort_values("total_contacts", ascending=False)
        result_df.to_csv(self.summary_path / "rejected_titles_by_region.csv", index=False)
        
        logger.info("Rejected summary generated: %s", str(self.summary_path / "rejected_titles_by_region.csv"))
        
        # Print rejected summary to console
        print("\n" + "="*80)
        print("REJECTED TITLES BY REGION SUMMARY")
        print("="*80)
        for _, row in result_df.head(15).iterrows():
            print(f"{row['country']} | Titles: {row['unique_titles']} | Contacts: {row['total_contacts']}")
        
        total_rejected = result_df["total_contacts"].sum()
        print(f"\nTotal Rejected Contacts: {total_rejected:,}")
        print("="*80)

    def _generate_focused_summary(self):
        """Generate both approved and rejected summaries"""
        self.summary_path.mkdir(parents=True, exist_ok=True)

        # Convert buffer to DataFrame
        approved_meta_df = pd.DataFrame(self._summary_buffer) if self._summary_buffer else pd.DataFrame(
            columns=["icp_category", "icp_tier", "country", "title", "Source File Name", "Resource"]
        )

        # --- FOCUSED: approved_titles_by_region ---
        if not approved_meta_df.empty:
            # Ensure country column is present
            if "country" not in approved_meta_df.columns:
                if "normalized_region" in approved_meta_df.columns:
                    approved_meta_df = approved_meta_df.rename(columns={"normalized_region": "country"})
                else:
                    approved_meta_df["country"] = approved_meta_df.get("country", "").fillna("").apply(normalize_text)

            # approved_titles_by_region: category, tier, country, unique_titles, total_contacts, sample_sources, sample_resources, sample_titles
            grouped = approved_meta_df.groupby(["icp_category", "icp_tier", "country"])
            rows = []
            for (cat, tier, country), g in grouped:
                unique_titles = g["title"].nunique()
                total_contacts = len(g)
                sources = ", ".join(sorted(set(g["Source File Name"].astype(str).tolist()))[:10])
                resources = ", ".join(sorted(set(g["Resource"].astype(str).tolist()))[:10])
                sample_titles = ", ".join(sorted(set(g["title"].astype(str).tolist()))[:10])
                rows.append({
                    "icp_category": cat,
                    "icp_tier": tier,
                    "country": country,
                    "unique_titles": unique_titles,
                    "total_contacts": total_contacts,
                    "sample_source_files": sources,
                    "sample_resources": resources,
                    "sample_titles": sample_titles
                })
            
            # Sort by total_contacts descending
            result_df = pd.DataFrame(rows).sort_values("total_contacts", ascending=False)
            result_df.to_csv(self.summary_path / "approved_titles_by_region.csv", index=False)
            
            logger.info("Focused summary generated: %s", str(self.summary_path / "approved_titles_by_region.csv"))
            
            # Print summary to console
            print("\n" + "="*80)
            print("APPROVED TITLES BY REGION SUMMARY")
            print("="*80)
            for _, row in result_df.head(20).iterrows():
                print(f"{row['icp_category']} | {row['icp_tier']} | {row['country']} | "
                      f"Titles: {row['unique_titles']} | Contacts: {row['total_contacts']}")
            
            total_approved = result_df["total_contacts"].sum()
            print(f"\nTotal Approved Contacts: {total_approved:,}")
            print("="*80)
        else:
            # Create empty result file
            pd.DataFrame([], columns=[
                "icp_category", "icp_tier", "country", "unique_titles", 
                "total_contacts", "sample_source_files", "sample_resources", "sample_titles"
            ]).to_csv(self.summary_path / "approved_titles_by_region.csv", index=False)
            logger.warning("No approved records found. Empty summary created.")

        # Generate rejected summary
        self._generate_rejected_summary()

# -----------------------
# CLI helper to load external YAML config
# -----------------------
def load_external_config(path: str) -> Dict[str, Any]:
    if not _HAS_YAML:
        raise RuntimeError("PyYAML is required to load an external config file.")
    with open(path, "r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh) or {}
    merged = dict(DEFAULT_CONFIG)
    for k, v in cfg.items():
        if isinstance(v, dict) and k in merged and isinstance(merged[k], dict):
            merged[k].update(v)
        else:
            merged[k] = v
    return merged

# -----------------------
# CLI entrypoint
# -----------------------
def main():
    parser = argparse.ArgumentParser(description="ICP Master Processor (simple contains-only matching)")
    parser.add_argument("config", nargs="?", help="Optional YAML config path (requires PyYAML).")
    args = parser.parse_args()

    if args.config:
        if not Path(args.config).exists():
            logger.error("Config file not found: %s", args.config)
            sys.exit(2)
        config = load_external_config(args.config)
    else:
        config = DEFAULT_CONFIG

    # ensure dirs exist
    Path(config["data_paths"]["input"]).mkdir(parents=True, exist_ok=True)
    Path(config["data_paths"]["output"]).mkdir(parents=True, exist_ok=True)
    Path(config["data_paths"]["rejected"]).mkdir(parents=True, exist_ok=True)
    Path(config["data_paths"]["approved"]).mkdir(parents=True, exist_ok=True)
    Path(config["data_paths"]["summary"]).mkdir(parents=True, exist_ok=True)

    processor = EnhancedICPProcessor(config)

    print("\nStarting Enhanced ICP Data Processing Pipeline")
    print("Using SIMPLE CONTAINS-ONLY matching")
    print("=" * 60)
    
    summary, breakdown = processor.process_directory(config["data_paths"]["input"])

    # Console report
    total_files = len(summary)
    total_records = sum(s["total_records"] for s in summary) if summary else 0
    total_approved = sum(s["approved_count"] for s in summary) if summary else 0
    total_rejected = sum(s["rejected_count"] for s in summary) if summary else 0
    approval_rate = (total_approved / total_records) if total_records else 0.0

    print(f"\nOverall Processing Summary:")
    print(f"Files Processed: {total_files}")
    print(f"Total Records: {total_records:,}")
    print(f"Approved Records: {total_approved:,}")
    print(f"Rejected Records: {total_rejected:,}")
    print(f"Overall Approval Rate: {approval_rate:.2%}")

    print(f"\nDetailed summary saved to: {config['data_paths']['summary']}/approved_titles_by_region.csv")
    print(f"Rejected summary saved to: {config['data_paths']['summary']}/rejected_titles_by_region.csv")
    print(f"Rejected records saved to: {config['data_paths']['rejected']}/")
    print(f"Rejected categories saved to: {config['data_paths']['output']}/Rejected_Categories/")
    print("Processing completed.")

if __name__ == "__main__":
    main()