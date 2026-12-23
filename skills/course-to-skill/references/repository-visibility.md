# Repository visibility

## Default rule

Create course projects as **private**. Make one public only after confirming redistribution rights for code, transcripts, references, examples, images, and supplementary materials.

## Private configuration

The private scaffold allows versioning ASR, reviewed transcripts, and references, but still ignores audio, video, models, and transient state.

After reviewing the local directory:

```bash
git init -b main
git add .
git commit -m "Initialize course skill"
gh repo create OWNER/REPOSITORY --private --source . --remote origin --push
```

## Public configuration

By default, the public scaffold ignores `corpus/transcripts/` and generated references. It publishes only infrastructure and templates until the rights holder confirms rights to the content.

Checklist before creating the remote:

1. Run a secret scan.
2. Confirm that there is no media and no signed URL.
3. Replace private examples with synthetic or public-domain fixtures.
4. Choose a license for the code.
5. Confirm in writing that the versioned content may be redistributed.

Only after confirmation:

```bash
git init -b main
git add .
git commit -m "Initialize course skill"
gh repo create OWNER/REPOSITORY --public --source . --remote origin --push
```

Creating a public repository is an external action, separate from generating the local skill. The scaffold never runs these commands automatically.
