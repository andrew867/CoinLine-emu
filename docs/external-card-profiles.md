# Versioned external card fixtures

An external profile selects existing magnetic or contact fixture files. It
does not generate account numbers, interpret classification ranges, change a
reader protocol or enable a payment application. Native recognition,
authorization, charged call detail and settlement require separate evidence.

Use `--card-profile /inputs/profile.json` on a package launcher or
`graphic_session.py`. The package also accepts `external_profile` under
`[cards]`. Do not combine the manifest with individual command-line card
overrides. The declared readers replace their existing fixture catalogue;
an omitted reader keeps its ordinary defaults.

The exact version-1 JSON fields are:

```json
{
  "schema": "coinline.external-card-profile.v1",
  "profile_id": "synthetic-reader-v1",
  "program_sha256": "<64 lowercase hexadecimal characters>",
  "readers": {
    "magnetic": [
      {"fixture": "cards/magnetic.json", "sha256": "<64 lowercase hexadecimal characters>"}
    ]
  }
}
```

`program_sha256` binds the profile to the complete mapped 1 MiB program,
including erased padding for a smaller image. `magnetic` and `contact` each
accept one to eight ordered descriptors. Fixture paths use forward slashes,
are relative to the manifest directory, and remain inside it. Copying the
complete directory preserves the profile. The fixture's exact bytes must
match its digest and its existing JSON reader type. Reader-device parsing
and application decisions remain in their existing implementations.

Unsupported versions, unknown fields, missing or changed fixtures, duplicate
paths, wrong reader type and a different program binding fail before launch.
Classification metadata cannot substitute for these explicit fixture inputs.
Run metadata records only the profile identifier, manifest digest and fixture
digests; it does not copy track or contact contents. Keep private fixture
contents and service credentials outside public packages and reports.

Regression plan: move a complete profile, run actual launcher preflight,
change the program or a fixture and verify rejection, reject unsupported and
classification-only manifests, and check package staging. Native acceptance
must then run the selected unchanged fixture through the real reader with
the compatible NCC-installed tables and exact service/instrument binding.
Component preflight alone does not close the payment gate.
