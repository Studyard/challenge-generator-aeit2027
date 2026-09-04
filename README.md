# Challenge Generator - AEIT 2027 version

This is a repo to be anonimized for AEIT 2027.

## Repo Structure

The repository is organized as follows:

```
challenge-generator-aeit2027/ 
├── src/ # Source code for the project 
│ ├── yoda/ # Main package directory 
│ │ ├── challenges/ # Code related to Challenge generation
│ │ │ ├── challenge_generator.py # Script for generating Challenges
│ │ │ ├── utils.py # Utility functions for Challenges 
│ │ ├── models/ # Code related to the available models
│ │ ├── ssh_tunnel.py # SSH tunneling utilities for models
│ ├── tests/ # Unit tests for the project 
│ ├── transcripts/ # transcriptions used to generate Challenges in the paper
├── generated_resources/ # Directory for generated outputs (e.g., generated Challenges) 
├── README.md # Project documentation 
├── # Poetry stuff
```

## Running the code

### Getting Started with Poetry

This project uses [Poetry](https://python-poetry.org/) to manage dependencies and environments. Follow the steps to install it.

Once Poetry is installed, navigate to the root of the repository and install the project dependencies:

```python
poetry install
```

This will create a virtual environment and install all required dependencies specified in the `pyproject.toml` file. 

To activate the virtual environment created by Poetry, run:

```python
poetry shell
```

This will start a shell session within the virtual environment.

### Running the Challenge Generator

To generate challenges based on a file, you should run:

```bash
python src/yoda/challenges/challenge_generator.py [--args]
```

The currently accepted args for this code can be seen with:

```bash
python src/yoda/challenges/challenge_generator.py --help
```

One usage example is:
```bash
python src/yoda/challenges/challenge_generator.py --subject "Human Computer Interface" --n_challenges "five" --language "Brazilian Portuguese" --transcript_file transcripts/example.txt --llm_model "qwen3:32b"
```

> Note that we're using models that are served by the University's resources. Therefore, you probably won't be able to use exactly the same code to run the code

