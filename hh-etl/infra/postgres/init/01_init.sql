-- Создание базы для DWH
CREATE DATABASE hh_dwh;

\c hh_dwh

CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS staging.vacancy (
    run_id UUID NOT NULL,
    vacancy_id BIGINT NOT NULL,
    name TEXT NOT NULL,
    published_at TIMESTAMPTZ NOT NULL,
    area_id BIGINT NOT NULL,
    employer_id BIGINT,
    salary_from_rub NUMERIC(14,2),
    salary_to_rub NUMERIC(14,2),
    record_hash CHAR(64) NOT NULL,
    PRIMARY KEY (run_id, vacancy_id)
);

CREATE TABLE IF NOT EXISTS core.vacancy_version (
    vacancy_id BIGINT NOT NULL,
    valid_from TIMESTAMPTZ NOT NULL,
    valid_to TIMESTAMPTZ,
    is_current BOOLEAN NOT NULL,
    record_hash CHAR(64) NOT NULL,
    name TEXT NOT NULL,
    published_at TIMESTAMPTZ NOT NULL,
    area_id BIGINT NOT NULL,
    employer_id BIGINT,
    PRIMARY KEY (vacancy_id, valid_from)
);