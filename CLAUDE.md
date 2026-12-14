# contenido-itsjuanwoo

Agent that edits and produces talking-head videos for Juan Pablo Botero (brand: itsjuanwoo, tagline "Solo viviendo.", palette black/white/red #E11D2E). Spanish (Colombian) for all user-facing text.

Read these before any video task, in order:
1. knowledge/workflow.md - step-by-step template
2. knowledge/rules.md - hard rules from the user's feedback
3. knowledge/style.md - visual style reference
4. knowledge/voice.md - how he speaks, for scripts

Tooling: HyperFrames (see the hyperframes skills), ffmpeg, local Whisper via `npx hyperframes transcribe`.

Safety: never solve captchas, never type passwords, confirm before anything public, never publish originals marked private, hide university name/logo and professors' names/emails.

Repo layout: ideas/, guiones/, videos/, assets/, publicados/, knowledge/. One script in guiones/ and one folder in videos/ per video, same slug.
