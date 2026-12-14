# Lab 0: GitLab CI/CD basics

Goal: learn how GitLab pipelines work before applying them to a network. Code is in [`gitlab-cicd-basics/`](../gitlab-cicd-basics/).

## Concepts learned

| Concept | Meaning |
|---|---|
| **Pipeline** | Everything GitLab runs automatically on each push, defined in `.gitlab-ci.yml` |
| **Stage** | A step of the pipeline (`build → test → deploy`). Stages run in order; if one fails, later ones don't run |
| **Job** | A named set of commands in a stage, run on a fresh machine called a **runner** |
| **Artifacts** | Files a job saves for later jobs or for download |
| **rules** | Conditions on when a job runs, e.g. only on the default branch |
| **image** | The Docker image a job runs in (`python:3.12`, `node:22`) |
| **JUnit report** | A standard XML test-result format. GitLab shows it in the pipeline's **Tests** tab |
| **CI/CD variables** | Settings and secrets passed to jobs, kept out of the code |

## Step 1: First pipeline

A three-stage pipeline (`build-job`, `test-job`, `deploy-job`). The build job writes `output/result.txt`; the test job checks it exists (`test -f`), which shows how artifacts pass between jobs. Breaking the test on purpose (`test -f missing.txt`) turned the pipeline red and stopped the deploy, which is the core value of CI.

Lesson: the pipeline file must be named exactly **`.gitlab-ci.yml`**, with the leading dot, in the repository root.

## Step 2: GitLab Pages

Added a job named `pages` that copies `index.html` into `public/`. GitLab adds a `pages:deploy` job automatically and serves the site at `https://<namespace>-<project>-<id>.gitlab.io`.

```yaml
pages:
  stage: deploy
  script:
    - mkdir public
    - cp index.html calculator.js public/
  artifacts:
    paths:
      - public
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

Lesson: `rules` stops practice branches from overwriting the live site.

## Step 3: Real tests on real code

- **Python** (`python-calculator/`): `calculator.py` + `test_calculator.py`, run with `pytest --junitxml=...` in a `python:3.12` job.
- **JavaScript** (`web-calculator/`): `calculator.js` is used by **both** the web page and the tests, run with Node's built-in runner in a `node:22` job, with a JUnit report.

The web calculator was deployed through Pages only after its tests passed.

Lessons:
- pytest only finds files named `test_*.py`. A wrong filename gave "collected 0 items" and **exit code 5**.
- Python on the runner does not make anything run in the browser. The website needs JavaScript.
- Unit tests checked the math but not the page wiring. A "power is not defined" error was only visible in the browser, and turned out to be the Pages deploy not having finished yet.

## Step 4: Branches and merge requests

Added a `power` (^) feature on a branch `add-power`:
1. Created the branch (**Code → Branches → New branch**).
2. Committed changes to `calculator.js`, `calculator.test.js` and `index.html` on that branch. Pipelines ran, but `pages` did not.
3. Opened a merge request into `main`, reviewed the **Changes** tab, and waited for the pipeline to pass.
4. Merged. The pipeline on `main` deployed the new version.

Lesson: "merged" is not "live". Wait for `pages:deploy` to pass before testing the site.

## Files

```
gitlab-cicd-basics/
├── web-calculator/
│   ├── .gitlab-ci.yml        # build, test (python + js), pages, deploy
│   ├── index.html            # calculator UI (+ − × ÷ ^)
│   ├── calculator.js         # math shared by page and tests
│   └── calculator.test.js    # node --test
└── python-calculator/
    ├── calculator.py
    └── test_calculator.py    # pytest
```

> The `web-calculator/.gitlab-ci.yml` also runs the Python tests, so in the original project all of these files sat in one repository root.
