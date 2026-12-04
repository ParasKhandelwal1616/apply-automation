from apply_bot.apply.llm_email import generate_llm_email
from apply_bot.config import Profile
from apply_bot.models import FilterResult, JobPost


def _profile() -> Profile:
    return Profile(
        full_name="Paras Khandelwal",
        email="parasprince161616@gmail.com",
        phone="+91 8989083778",
        linkedin="https://linkedin.com/in/paras-khandelwal",
        github="https://github.com/ParasKhandelwal1616",
        batch="2027",
        degree="B.Tech",
        branch="Computer Science and Engineering",
        college="MITS Gwalior",
        current_company="omniXM",
        current_role="Trainee Engineer",
        proof_points=["Shipped production React/Next and Node APIs at omniXM."],
        skills=["React and Next.js frontend", "Node.js, Express, TypeScript"],
    )


def test_hr_template_fills_role_and_company(settings):
    settings.gemini_api_key = ""
    settings.grok_api_key = ""
    profile = _profile()
    post = JobPost(
        company="Acme Labs",
        role="Backend Engineer",
        source_fingerprint="hr1",
        raw_text="We need a backend engineer in Bengaluru.",
    )
    draft, source, problems = generate_llm_email(
        post, profile, FilterResult(verdict="SEND", reason="company_domain"), settings
    )
    assert source == "hr_template"
    assert problems == []
    assert draft.subject == "Application for Backend Engineer | Paras Khandelwal"
    assert draft.body.startswith("Hi Hiring Team,")
    assert "apply for the Backend Engineer position at Acme Labs" in draft.body
    assert "B.Tech" in draft.body
    assert "Computer Science" in draft.body
    assert "Trainee Engineer at omniXM" in draft.body
    assert "IIT Kharagpur" not in draft.body
    assert "LogiXair" not in draft.body
    assert "Please find my resume attached" in draft.body
    assert "Email: parasprince161616@gmail.com" in draft.body
    assert "+91 8989083778" in draft.body
    assert "LinkedIn: https://linkedin.com/in/paras-khandelwal" in draft.body
    assert "GitHub: https://github.com/ParasKhandelwal1616" in draft.body


def test_skip_cover_is_short_hr_mail(settings):
    settings.gemini_api_key = ""
    settings.grok_api_key = ""
    profile = _profile()
    post = JobPost(
        company="Acme Labs",
        role="SDE",
        source_fingerprint="hr2",
        raw_text="Please skip cover letter. Send resume only.",
    )
    draft, source, _ = generate_llm_email(
        post, profile, FilterResult(verdict="SEND", reason="ok"), settings
    )
    assert source == "minimal"
    assert "Please find my resume attached" in draft.body
    assert "Trainee Engineer at omniXM" not in draft.body
    assert "Email: parasprince161616@gmail.com" in draft.body
