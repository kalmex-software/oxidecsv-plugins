# OxideCSV community submissions

This repository accepts source for review. The current pilot covers Luau plugins that read one column and append a new column. An accepted pull request does not publish a release or grant an official badge.

See [Contributing](CONTRIBUTING.md) and [private reporting](SECURITY.md). Use synthetic data in submissions.

## Checks

With Python 3.11 or newer, run these from the repository root.

```sh
python3 -I validate.py
python3 -B -m unittest -v
python3 -I validate.py --folder plugins/community/YOUR-NAMESPACE/YOUR-ID
```

The first command checks the example. The third checks your files after you replace the path. Add `--package /path/to/new-file.oxideplugin` to build a local import for your own testing. The destination must be new.

CI checks metadata, files, declared permissions, ownership, updates and fixture shape. It never executes submitted Luau. Maintainers must verify licence terms, source, dependencies, runtime behaviour and expected outputs separately before approval. No registry credentials belong here.
