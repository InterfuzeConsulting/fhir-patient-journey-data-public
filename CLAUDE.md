# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains FHIR and other data definitions, FHIR Patient Journey data generation scripts, and Python code to push FHIR data to Azure FHIR servers. 

## Development Commands

[Add your common commands here as you develop them, such as:]
- How to build the project

Create FHIR Resources for an Interstate GP Visit Patient Journey. 

Interstate GP Visit Workflow: 

1. Health Record Management

Comfortable with basic technology, Jeramy Ezra Banks (73 years) uses a smartphone app to manage his healthcare records.

2. Interstate Travel

Jeramy travels interstate to Queensland for a holiday.

He checks that his patient summary has been updated by his local WA GP following a recent admission to hospital prior to travelling.

3. GP Visit

Feeling unwell, Jeramy books an appointment with a Queensland GP.

4. Begin GP Consultation

During Queensland GP consultation, Jeramy provides access to his updated patient summary via Consent.

5. Patient Summary Retrieval

The Queensland GP retrieves Jeramy’s up-to-date patient summary from his local WA GP.

6. Continue GP Consultation

The Queensland GP uses the patient summary to support care decisions during the consultation.

7. Patient Summary Update

The interstate GP provides an updated patient summary if required, along with writing to Jeramy’s usual GP.

Create a FHIR R4 resouces that I can POST to 2 separate FHIR servers, one for Local WA GP and other one for Interstate Queensland GP. 

Each resource ishould be as fully populated with valid elements where possible. Each resource should be a POST request to the FHIR servers.

Populate connected resources that represent a patient’s visit to a Local WA GP for their FHIR Server

A Patient resource where the patient Jeramy Ezra Banks  is 73 years old

A Practitioner resource that represents the patient’s Local WA general practitioner

An Organization resource that represents the Local WA GP’s surgery

An Encounter resource that represents the patient’s appointment at 10:30am at Local WA GP

An Encounter resource that represents the visit to the Local WA GP 

An Observation resource that captures a high blood pressure and sugar readings for the patient

A Condition resource where the doctor identifies the patient’s high blood pressure and diabeties

A MedicationRequest resource that captures the medication the doctor prescribed to the patient

A Medication resource that captures the type of medication prescribed

A Patient Summary resource that could be shared with the Interstate Queensland GP

Populate connected resources that represent a patient’s visit to a Interstate Queensland GP for their FHIR Server

A Practitioner resource that represents the patient’s Interstate Queensland general practitioner

An Organization resource that represents the Interstate Queensland GP’s surgery

A Patient resource where the patient Jeramy Ezra Banks  is 73 years old

An Encounter resource that represents the patient’s appointment at 9:00am at Interstate Queensland GP

A Patient consent for the Local WA GP to share Patient Summary with the Interstate Queensland GP

A Patient Summary bundle that is the snaphot of the Patient Summary (complete snapshot) shared by the Local WA GP with the Interstate Queensland GP to be saved in their FHIR Server

An Observation resource that captures a high blood pressure for the patient

A Condition resource where the Interstate Queensland GP identifies the patient’s high blood pressure

A MedicationRequest resource that captures the medication the Interstate Queensland GP prescribed to the patient

A Medication resource that captures the type of medication prescribed

A Patient Summary resource that could be shared by the Queenslan GP with the Local WA GP to close the loop.

Ensure that FHIR R4 resources are used, that all resource references are correctly connected and that each CodeableConcept used is valid and appropriate.

The FHIR resource should successfully POST into any FHIR R4 server.

Once the FHIR Resources are created for each of the FHIR Server, provide me with Python scripts to push the FHIR resoures to respective FHIR server in a logical sequence of Patient Journey

- How to run tests
- How to lint code
- How to run a single test

## Architecture and Structure

[Add high-level architecture details here as the project develops, such as:]
- Main components and their relationships
- Data flow between components
- Key design patterns used

## Getting Started

[Add setup instructions here as needed, such as:]
- Prerequisites
- Installation steps
- Configuration requirements

## Notes for Claude Code

[Add any specific instructions for Claude Code here, such as:]
- Preferred coding styles
- Testing approaches
- Deployment considerations