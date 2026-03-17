-- Backend Database Setup for Resume Analyzer
-- This schema represents the structured data we will extract from the unstructured PDFs.

CREATE TABLE candidates (
    candidate_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    email VARCHAR(255) UNIQUE,
    phone_number VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE resumes (
    resume_id SERIAL PRIMARY KEY,
    candidate_id INT REFERENCES candidates(candidate_id) ON DELETE CASCADE,
    file_name VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    parsing_status VARCHAR(50) DEFAULT 'PENDING' -- PENDING, PROCESSING, COMPLETED, FAILED
);

CREATE TABLE resume_skills (
    skill_id SERIAL PRIMARY KEY,
    resume_id INT REFERENCES resumes(resume_id) ON DELETE CASCADE,
    skill_name VARCHAR(100) NOT NULL,
    confidence_score DECIMAL(5, 4) -- Store the model's confidence in this extraction
);

CREATE TABLE resume_experience (
    experience_id SERIAL PRIMARY KEY,
    resume_id INT REFERENCES resumes(resume_id) ON DELETE CASCADE,
    company_name VARCHAR(255),
    job_title VARCHAR(255),
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN DEFAULT FALSE,
    description TEXT
);

CREATE TABLE resume_education (
    education_id SERIAL PRIMARY KEY,
    resume_id INT REFERENCES resumes(resume_id) ON DELETE CASCADE,
    institution_name VARCHAR(255),
    degree VARCHAR(255),
    field_of_study VARCHAR(255),
    start_date DATE,
    end_date DATE
);

-- Indexes for faster querying
CREATE INDEX idx_resumes_candidate ON resumes(candidate_id);
CREATE INDEX idx_skills_resume ON resume_skills(resume_id);
CREATE INDEX idx_experience_resume ON resume_experience(resume_id);
CREATE INDEX idx_education_resume ON resume_education(resume_id);
