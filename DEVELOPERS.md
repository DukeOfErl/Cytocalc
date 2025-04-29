# Developer's Guide

Welcome to the project! 
This guide will help you set up your development environment and provide guidelines for contributing to the project.


## Development Environment

### Prerequisites
see pyproject.toml and requirements.txt (requirements.txt will be verified as part of install process)

### Getting Started

The [Cytocalc documentation](https://vadakkeputha.pages.gwdg.de/csmparser) provides detailed instructions on installing and using Cytocalc.

## Code architecture

Cytocalc provides :class:`.CSMSimulation` and :class:`.CSMFrame` objects.
A :class:`.CSMSimulation` contains a list of :class:`.CSMFrame` objects, which can be accessed using the ``frames`` attribute.

The following figure provides an overview of the code architecture for the project. It illustrates the main packages and modules, their relationships, and how they interact with each other. 

![Code Architecture](/docs/diagrams/packages_cytocalc.png)

The following figure provides an overview of the classes and data structures used in the project. It shows the relationships between different classes, their attributes, and methods. 

![Classes and Data structures](/docs/diagrams/classes_cytocalc.png)


(The above UML diagrams are automatically generalted by Pylint's pyreverse)
```bash
pyreverse -o png -p cytocalc ./src/cytocalc/ 
```

![The CSMSimulation structure](/docs/diagrams/CSMSimulation_architecture.png)



### Class context for parsing cytosim report files
- The CSMFrame class is used either to conduct a measurement on a single frame, or can be called by CSMSimulation to construct a time series of frames. An object of the CSMFrame class contains a pandas dataframe 'data' holding the data from a single cytosim saved frame, and an added attribute 'time'.


- The CSMSimulation class is used to conduct a measurement on a time series of frames. An object of CSMSimulation class has an attribute 'frames' which is a list whose elements are supposed to contain objects of CSMFrame class. It also has a params attribute.  

Cytocalc can parse both the cytosim single file 'report' of a full simulation and the multiple file 'reportF' which produces a file per saved cytosim frame.

When implementing new functionality:
#. Check if the function is meaningful for a frame or the entire simulation:
   - Radius of the Network (:meth:`.compute_radius`) is a method of :class:`.CSMFrame`.
   - Rate of Contraction (:meth:`.contraction_rate`) is a method of :class:`.CSMSimulation`.
#. Functions like :func:`.theoretical_cont_rate` which do not directly use Cytosim data 
   can be placed in ``helper.py``.
#. The data in a :class:`.CSMFrame` is accessible as either a Pandas dataframe(``pandas_obj``) or a Numpy array (``np_obj``).

## Development Workflow

![Git workflow and CI](/docs/diagrams/git_workflow.png)


### Branch Naming Convention
- Feature branches: `feature/descriptive-name`
- Bug fixes: `fix/issue-description`
- Documentation: `docs/what-changed`
- Release branches: `release/version-number`

### Code Standards and Style
This project follows PEP 8 style guidelines. We use the following tools to maintain code quality:
- Use meaningful variable and function names.
- Write docstrings for all functions and classes.
- Black for code formatting
- isort for import sorting
<!-- to be considered later:
- flake8 for style guide enforcement
- mypy for static type checking
-->

Run the following commands before committing:
```bash
black .
isort .
```
<!-- to be considered later:
flake8 .
mypy .
-->

### Testing
We use pytest for our test suite. Tests are located in the `tests/` directory.

To run tests:
```bash
pytest
```

For test coverage:
```bash
pytest --cov=src tests/
```

<!-- to be considered later:
### Pre-commit Hooks
We use pre-commit hooks to ensure code quality. Install them:
```bash
pre-commit install
```
-->


### Making Changes
1. Switch to 'dev' branch or an offshooting branch 
2. Create a new branch for your changes
3. Make your changes
4. Write or update tests as needed
5. Run the full test suite
6. Commit your changes using conventional commit messages:
   ```
   feat: add new feature
   fix: resolve bug
   docs: update documentation
   test: add tests
   refactor: improve code structure
   ```
6. Push your branch
7. If branch work done, create a Merge Request (see below)

## Merge Request Process

1. Update documentation for any new features or changes
2. Ensure all tests pass and code quality checks succeed
3. Add a description of your changes to CHANGELOG.md
4. Open a Merge Request to 'dev' branch (or to offshooting branch) and request review from at least one team member
5. Address any review comments
6. Ask another member (with member priviliges) to Merge 

![Git workflow and CI](/docs/diagrams/git-branch-strategy.png)


<!-- to be considered later:

## Release Process

1. Update version number in `setup.py`
2. Update CHANGELOG.md with release notes
3. Create a release branch: `release/x.y.z`
4. Create and push a tag:
   ```bash
   git tag -a vx.y.z -m "Release version x.y.z"
   git push origin vx.y.z
   ```
-->

## Documentation
- Keep docstrings up to date using Google-style format
- Update README.md for user-facing changes
- Update API documentation for public interfaces
- Cytocalc uses `Sphinx <www.sphinx-doc.org>`_ to automatically generate code documentation.
   Hence, we strongly suggest using `docstrings <https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#google-vs-numpy>`_.



## Getting Help
- Check existing issues and pull requests
- Create a new issue for bugs or feature requests
- Contact project maintainers through appropriate channels

## License
Ensure all new code complies with the project's license terms.