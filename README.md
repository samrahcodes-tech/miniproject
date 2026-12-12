# Classwise student performance predictor

A small Flask website that estimates an academic score from attendance, study time, a previous score, assignment completion, and sleep. It uses a scikit-learn `RandomForestRegressor`.

The site also includes a practical study guide, a browser-saved weekly planner, a Focus Studio with a customizable study/break timer, and a supportive wellbeing guide. After submitting a prediction, a five-slide dashboard shows the estimate, an input graph, a metric scoreboard, simple observations, and suggested next steps. The planner checklist and focus-session count are stored locally in the current browser.

## Run locally

1. Use Python 3.10 or newer.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies and start the app:

   ```powershell
   pip install -r requirements.txt
   python app.py
   ```

4. Open <http://127.0.0.1:5000>.

## Publish the source code to GitHub

GitHub Pages cannot run this Flask/Python application by itself. Use GitHub to store the code, then deploy the app to a Python host such as Render.

1. Sign in to GitHub and create a **new empty repository**. Do not initialize it with a README, license, or `.gitignore`.
2. In VS Code, open this project folder and use **Source Control → Initialize Repository** if prompted. Review the file list and make sure `.venv`, `.env`, and private student data are not included.
3. Stage the project files, enter a commit message such as `Add Classwise student predictor`, and commit.
4. Choose **Publish to GitHub** in VS Code's Source Control view and select the new repository. Alternatively, copy the repository URL from GitHub and run these commands from the project folder, replacing the placeholder URL:

   ```powershell
   git add .
   git commit -m "Add Classwise student predictor"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
   git push -u origin main
   ```

   If your branch has a different name, replace `main` with that branch name. GitHub may ask you to sign in or authorize Git Credential Manager; never put a password or access token in the Git remote URL.

The [GitHub Actions workflow](./.github/workflows/tests.yml) runs the unit tests on pushes and pull requests.

## Deploy the GitHub repository with Render

The repository includes a [Render Blueprint](./render.yaml) that installs dependencies, starts Flask with Gunicorn, and checks the home page.

1. Sign in to Render and connect your GitHub account.
2. In Render, choose **New → Blueprint**, select your repository, and apply the `render.yaml` configuration.
3. Wait for the first build and deployment to finish successfully.
4. Open the `onrender.com` address shown on the Render service page and share it.

Render's free service may go idle when unused and can take a little time to respond on its next visit. A public website address is created only after deployment succeeds.

## About the model

This starter app trains on generated sample data when it starts. The generated examples are not real student records and the prediction is not a validated measure of academic performance. For a meaningful project, use an appropriately collected and consented dataset, document its limitations, and evaluate the model on held-out data before relying on its outputs. Do not use the estimate to make high-stakes decisions about students.

To use a real dataset, replace `build_demo_model()` in `app.py` with data loading, preprocessing, and model training for your dataset. Keep the input feature names and order aligned with `FEATURES`, then measure performance on data that was not used for training.
