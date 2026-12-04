from apply_bot.apply.generator import generate_draft
from apply_bot.config import Profile, load_profile
from apply_bot.filter.legitimacy import FilterResult
from apply_bot.models import JobPost


def _profile() -> Profile:
    profile = load_profile()
    if profile.full_name:
        return profile
    return Profile(full_name="Applicant", batch="2027")


def test_template_uses_application_subject_and_signature(settings):
    settings.gemini_api_key = ""
    settings.grok_api_key = ""
    profile = _profile()
    post = JobPost(
        company="RoadVision AI",
        role="SDE Intern",
        source_fingerprint="g",
        raw_text="Build APIs with FastAPI and React dashboards.",
        requirements=["FastAPI", "React", "AWS"],
    )
    result = FilterResult(verdict="SEND", reason="company_domain")
    draft = generate_draft(post, profile, result, settings)
    assert "Application for SDE Intern" in draft.subject
    assert profile.full_name.split()[0] in draft.subject or "SDE Intern" in draft.subject
    assert "RoadVision AI" in draft.body
    if profile.github:
        assert f"GitHub: {profile.github}" in draft.body
    if profile.email:
        assert profile.email in draft.body
    assert "I am writing to express my interest" not in draft.body


def test_template_follows_jd_subject_format(settings):
    settings.gemini_api_key = ""
    settings.grok_api_key = ""
    profile = _profile()
    post = JobPost(
        company="Acme",
        role="SDE Intern",
        source_fingerprint="s",
        raw_text="Subject: SDE Intern - [Your Name]\nApply to jobs@acme.dev",
    )
    result = FilterResult(verdict="REVIEW", reason="personal_email")
    draft = generate_draft(post, profile, result, settings)
    assert "SDE Intern" in draft.subject
    assert profile.full_name in draft.subject


def test_skip_cover_keeps_signature(settings):
    settings.gemini_api_key = ""
    settings.grok_api_key = ""
    profile = _profile()
    post = JobPost(
        company="RoadVision AI",
        role="SDE Intern",
        source_fingerprint="c",
        raw_text="Please skip cover letter. Send resume only.",
    )
    result = FilterResult(verdict="SEND", reason="company_domain")
    draft = generate_draft(post, profile, result, settings)
    assert "Please find my resume" in draft.body
    if profile.github:
        assert f"GitHub: {profile.github}" in draft.body
