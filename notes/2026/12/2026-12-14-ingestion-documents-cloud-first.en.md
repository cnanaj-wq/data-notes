---
titre: Cloud-first document ingestion — Cloud Run Job, Cloudflare R2 and no secrets in Git
langue: en
---

## 1. Problem

An enterprise RAG system has to read thousands of documents: contracts, procedures, price lists. Processing them on a developer workstation raises three issues: the full corpus does not belong on a laptop, extraction (OCR, tables) needs memory, and storage access keys too often end up in a versioned file.

## 2. Context

In `RAG-Enterprise-Lab`, the simulated catalog models 5,000 document resources. The architecture is cloud-first: the workstation is for development, not for storing or processing the corpus. Document extraction is handled by Docling, an open-source library that turns PDFs into structured text.

## 3. Technical solution

Processing runs in a Cloud Run job, an ephemeral execution that starts, processes a batch of documents and stops. Raw documents are read from a Cloudflare R2 bucket (`raw/`), results are written to `processed/`; the bucket also has a `quarantine/` folder. R2 keys are never in the repository: Secret Manager injects them at run time.

```yaml
env:
  - name: R2_ACCESS_KEY_ID
    valueFrom: { secretKeyRef: { name: r2-access-key-id, key: latest } }
  - name: LIMIT
    value: "50" # progression 1 -> 10 -> 50 -> 500 -> 5000, voir docs/ingestion
```

## 4. Architecture or implementation

![Cloud-first ingestion: R2, Cloud Run Job, R2, PostgreSQL and pgvector](../../../img/notes/ingestion-cloud-first.en.svg)

Editable diagram: [ingestion-cloud-first.en.drawio](../../../img/notes/ingestion-cloud-first.en.drawio).

Cloud Build builds the worker image and publishes it to Artifact Registry; the job references it by digest (`@sha256`), which guarantees that the image that runs is the one that was built. The job is limited to 15 minutes, 2 CPUs and 8 GB of memory, with no automatic restart. PyTorch is installed in its CPU version, since the job has no GPU. The extracted text then feeds PostgreSQL with the pgvector extension. Cloud Shell is used to administer and troubleshoot; it is not part of the execution.

## 5. Results achieved or expected

Achieved: an ingestion chain that runs with no secret in Git and no corpus on the workstation, with traceable images. The interactive demo relies on a controlled subset of documents that are actually parsed, chunked and indexed. Expected: scaling up in steps, from 1 to 10, 50, 500 and then 5,000 documents. The repository is set to the 50-document step: this is the ongoing part.

## 6. Limits and lessons learned

The corpus is synthetic. Moving to the higher steps will show whether 15 minutes and 8 GB are enough per batch, or whether the job's tasks need to run in parallel.

Lesson learned: scaling up in steps is more useful than a single run on the whole corpus. Each step reveals a different issue (file format, memory, duration) while it is still cheap to fix.

## 7. References and GitHub repository

- Repository: [cnanaj-wq/RAG-Enterprise-Lab](https://github.com/cnanaj-wq/RAG-Enterprise-Lab)
- Google Cloud, create Cloud Run jobs: [Create jobs](https://cloud.google.com/run/docs/create-jobs)
- Google Cloud, secrets in a Cloud Run job: [Configure secrets for jobs](https://cloud.google.com/run/docs/configuring/jobs/secrets)
- Cloudflare R2, S3 API compatibility: [S3 API compatibility](https://developers.cloudflare.com/r2/api/s3/api/)
- Docling, official repository: [docling-project/docling](https://github.com/docling-project/docling)
