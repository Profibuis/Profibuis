# Deploying VALUEOS to Google

This website is zero-build, pure static HTML/CSS/JavaScript and includes configuration files for Google's three most common hosting services.

---

## Option 1: Firebase Hosting (Recommended — Fast CDN & Free SSL)

1. Install Firebase CLI (if not already installed):
   ```powershell
   npm install -g firebase-tools
   ```
2. Sign in and initialize your Google/Firebase project inside `c:\Users\karth\Desktop\ValueOS`:
   ```powershell
   firebase login
   firebase use --add
   ```
   *(Select or create your Firebase project when prompted; `firebase.json` is already configured.)*
3. Deploy:
   ```powershell
   firebase deploy --only hosting
   ```

---

## Option 2: Google Cloud Run (Containerized via `Dockerfile`)

1. Authenticate and select your Google Cloud Project:
   ```powershell
   gcloud auth login
   gcloud config set project YOUR_GCP_PROJECT_ID
   ```
2. Build and deploy directly from source:
   ```powershell
   gcloud run deploy valueos-web --source . --region us-central1 --allow-unauthenticated
   ```

---

## Option 3: Google App Engine (`app.yaml`)

1. Deploy using the included `app.yaml`:
   ```powershell
   gcloud app deploy app.yaml
   ```

---

## Option 4: Google Cloud Storage (Static Website Bucket)

1. Create a bucket and upload the HTML and `assets/` files:
   ```powershell
   gcloud storage buckets create gs://YOUR_BUCKET_NAME --location=US
   gcloud storage cp -r index.html platform.html demo.html strategy.html about.html 404.html assets gs://YOUR_BUCKET_NAME
   gcloud storage buckets update gs://YOUR_BUCKET_NAME --web-main-page-suffix=index.html --web-error-page=404.html
   ```
