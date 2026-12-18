# Tools of the documentation

The consistency checks and the generators of the documentation in `docs/src`. They are Python 3 programs that use the standard library only. They are run from the root of the repository.

## Checks

```sh
sh docs/tools/check.sh
```

The command runs every check and compares each generated file with the output of its generator. It changes no file. The publication workflow, `.github/workflows/docs.yml`, runs the same command before it builds the book.

Lines that begin with `WARN` ask for a look by a person and do not fail the run.

## Generators

Some files of `docs/src` are generated and are not edited by hand. After a change of their input, the generator is run again.

| Generated | Command | Input |
|---|---|---|
| `SUMMARY.md`, and the document map in `index.md` | `python3 docs/tools/gen_nav.py` | The titles of the documents |
| `reference/sources.md` | `python3 docs/tools/srcrefs.py register` | `sources-head.md`, `sources-master.md`, the citations in the documents, and `validation/vt-039/evidence/results.txt` |
| The link definitions after the line `<!-- source-links -->` of each document | `python3 docs/tools/srcrefs.py links` | The citations in the document |
| Section 6 of `requirements/acceptance.md` | `python3 docs/tools/build_acceptance.py docs/src` | The requirement records and the verification items |

## Additions

| Addition | Where it is entered |
|---|---|
| A source | A row of `sources-master.md`. The header of the register, with its version and date, is in `sources-head.md` |
| A document, an ADR, a validation task | `DOC_IDS`, `ADR_MAX`, `VT_MAX` in `lint.py` |
