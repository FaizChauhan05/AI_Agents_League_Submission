import json
import os
from statistics import mean

import streamlit as st
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Reasoning Agents Starter Kit", layout="wide")

st.title("Reasoning Agents Starter Kit")
st.caption("Challenge A: Enterprise Learning System | synthetic demo data only")
st.info(
    "This demo uses clearly fabricated learners, documents, and work signals only. "
    "Do not connect real employee data, customer data, or PII."
)

PROJECT_ENDPOINT = os.getenv("AZURE_AI_PROJECT_ENDPOINT") or os.getenv("FOUNDRY_PROJECT_ENDPOINT", "")
AGENT_NAME = os.getenv("AZURE_AI_AGENT_NAME") or os.getenv("FOUNDRY_AGENT_NAME", "maggie123405")

SYNTHETIC_KNOWLEDGE_BASE = [
    {
        "doc_id": "KB-101",
        "title": "AZ-204 Cloud App Patterns",
        "skills": ["Azure Functions", "App Service", "Identity"],
        "certifications": ["AZ-204"],
        "summary": "Approved notes on event-driven app design, deployment choices, and managed identity basics.",
    },
    {
        "doc_id": "KB-102",
        "title": "AZ-204 Storage and Integration Guide",
        "skills": ["Storage", "Messaging", "Integration"],
        "certifications": ["AZ-204"],
        "summary": "Grounded material for storage, queues, and integration patterns used in Azure application builds.",
    },
    {
        "doc_id": "KB-201",
        "title": "AZ-400 Delivery and Release Playbook",
        "skills": ["CI/CD", "GitHub Actions", "Release Management"],
        "certifications": ["AZ-400"],
        "summary": "Approved content for delivery pipelines, deployment gates, and release management practices.",
    },
    {
        "doc_id": "KB-301",
        "title": "DP-900 Data Fundamentals Pack",
        "skills": ["Relational Data", "Analytics", "Storage"],
        "certifications": ["DP-900"],
        "summary": "Foundational knowledge for data concepts, analytics terms, and platform basics.",
    },
    {
        "doc_id": "KB-401",
        "title": "PL-900 Power Platform Basics",
        "skills": ["Low-code", "Automation", "Apps"],
        "certifications": ["PL-900"],
        "summary": "Beginner-friendly materials on automation, app building, and workflow creation.",
    },
    {
        "doc_id": "KB-402",
        "title": "Certification Study Habits Handbook",
        "skills": ["Study Plan", "Practice Exams", "Focus Blocks"],
        "certifications": ["AZ-204", "AZ-400", "DP-900", "PL-900"],
        "summary": "Approved guidance for planning sessions, spacing practice, and validating readiness.",
    },
]

ROLE_REQUIREMENTS = {
    "Cloud Engineer": {
        "certification": "AZ-204",
        "required_skills": ["Azure Functions", "App Service", "Identity", "Storage"],
        "pass_threshold": 75,
        "next_step": "AZ-204 exam booking readiness review",
    },
    "DevOps Engineer": {
        "certification": "AZ-400",
        "required_skills": ["CI/CD", "GitHub Actions", "Release Management"],
        "pass_threshold": 78,
        "next_step": "AZ-400 advanced delivery assessment",
    },
    "Data Analyst": {
        "certification": "DP-900",
        "required_skills": ["Relational Data", "Analytics", "Storage"],
        "pass_threshold": 72,
        "next_step": "DP-900 role expansion review",
    },
    "Low-Code Builder": {
        "certification": "PL-900",
        "required_skills": ["Low-code", "Automation", "Apps"],
        "pass_threshold": 70,
        "next_step": "PL-900 production workflow readiness",
    },
}

SYNTHETIC_LEARNERS = [
    {
        "learner_id": "L-1001",
        "team": "TEAM-A",
        "role": "Cloud Engineer",
        "certification": "AZ-204",
        "readiness": 67,
        "weekly_study_hours": 6,
        "meeting_load": "Medium",
        "focus_windows": ["08:30-10:00", "16:00-17:00"],
        "risk": "Needs more hands-on practice with identity and storage scenarios.",
    },
    {
        "learner_id": "L-1002",
        "team": "TEAM-A",
        "role": "DevOps Engineer",
        "certification": "AZ-400",
        "readiness": 78,
        "weekly_study_hours": 5,
        "meeting_load": "High",
        "focus_windows": ["07:30-08:30", "17:00-18:00"],
        "risk": "Pipeline design is strong, but release management still needs review.",
    },
    {
        "learner_id": "L-1003",
        "team": "TEAM-A",
        "role": "Data Analyst",
        "certification": "DP-900",
        "readiness": 84,
        "weekly_study_hours": 4,
        "meeting_load": "Low",
        "focus_windows": ["09:00-11:00", "15:00-16:00"],
        "risk": "Ready for a final pass on analytics vocabulary and storage tradeoffs.",
    },
    {
        "learner_id": "L-1004",
        "team": "TEAM-A",
        "role": "Low-Code Builder",
        "certification": "PL-900",
        "readiness": 58,
        "weekly_study_hours": 7,
        "meeting_load": "Medium",
        "focus_windows": ["10:00-12:00", "18:00-19:00"],
        "risk": "Needs more practice with automation flows and app design basics.",
    },
]


def normalize_project_endpoint(endpoint: str) -> str:
    """Accept either the project root or a full agent URL and return the project root."""
    endpoint = (endpoint or "").strip().rstrip("/")
    agent_marker = "/agents/"
    if agent_marker in endpoint:
        return endpoint.split(agent_marker, 1)[0]
    return endpoint


def is_foundry_ready() -> bool:
    return bool(normalize_project_endpoint(PROJECT_ENDPOINT) and AGENT_NAME)


@st.cache_resource
def get_project_client():
    return AIProjectClient(
        endpoint=normalize_project_endpoint(PROJECT_ENDPOINT),
        credential=DefaultAzureCredential(),
        allow_preview=True,
    )


def get_learner(learner_id: str) -> dict:
    return next(learner for learner in SYNTHETIC_LEARNERS if learner["learner_id"] == learner_id)


def get_team_members(team_name: str) -> list[dict]:
    return [learner for learner in SYNTHETIC_LEARNERS if learner["team"] == team_name]


def score_document(document: dict, learner: dict) -> int:
    role_skills = set(ROLE_REQUIREMENTS[learner["role"]]["required_skills"])
    doc_skills = set(document["skills"])
    skill_overlap = len(role_skills & doc_skills)
    cert_bonus = 1 if learner["certification"] in document["certifications"] else 0
    study_habits_bonus = 2 if "Study Habits" in document["title"] else 0
    direct_cert_bonus = 3 if learner["certification"] in document["title"] else 0
    return (skill_overlap * 3) + cert_bonus + study_habits_bonus + direct_cert_bonus


def curate_learning_paths(learner: dict) -> list[dict]:
    ranked = sorted(
        SYNTHETIC_KNOWLEDGE_BASE,
        key=lambda doc: score_document(doc, learner),
        reverse=True,
    )
    selected = [doc for doc in ranked if score_document(doc, learner) > 0]
    return selected[:4]


def build_learning_path_report(learner: dict, docs: list[dict], role_requirements: dict) -> str:
    lines = [
        f"**Personalized Learning Path Recommendation for Learner {learner['learner_id']}** "
        f"({learner['role']}, {learner['certification']})",
        f"Current Readiness: {learner['readiness']} (Goal: {role_requirements['pass_threshold']}+)",
        f"Weekly Study Time: {learner['weekly_study_hours']} hours",
        f"Risk Note: {learner['risk']}",
        f"Focus Windows: {', '.join(learner['focus_windows'])}",
        "",
        "**Recommended Study Plan**",
        "| Priority | Document | Focus Area | Rationale |",
        "| --- | --- | --- | --- |",
    ]

    priority_labels = ["1", "2", "3", "Optional"]
    rationale_templates = {
        "KB-101": "Strengthen understanding of event-driven apps and managed identity basics to mitigate identity risk. Covers core AZ-204 skills.",
        "KB-102": "Emphasize hands-on practice with storage scenarios, addressing the identified gap and critical AZ-204 skill.",
        "KB-402": "Optimize weekly sessions using approved study techniques aligned to medium meeting load and focus blocks.",
        "KB-301": "Useful for underpinning storage knowledge but secondary to direct AZ-204 topics.",
    }
    for index, doc in enumerate(docs[:4]):
        priority = priority_labels[index] if index < len(priority_labels) else str(index + 1)
        lines.append(
            f"| {priority} | {doc['doc_id']}: {doc['title']} | {', '.join(doc['skills'])} | {rationale_templates.get(doc['doc_id'], doc['summary'])} |"
        )

    lines.extend(
        [
            "",
            "**Tactical Recommendations**",
            f"- Schedule study blocks in focus windows, ideally with 90-minute sessions on KB-101 and KB-102 alternately to boost mastery of identity and storage.",
            f"- Integrate hands-on labs and practice exams from KB-402 during the last hour of weekly study to simulate exam conditions.",
            f"- Monitor readiness score progression weekly; target a rise above {role_requirements['pass_threshold']} to proceed with {learner['certification']} exam booking readiness review.",
            "",
            f"This plan directly aligns with role-required skills, addresses current readiness gaps, and leverages curated {learner['certification']}-authoritative content for an effective certification path.",
        ]
    )
    return "\n".join(lines)


def build_study_plan(learner: dict, docs: list[dict]) -> list[dict]:
    weekly_hours = learner["weekly_study_hours"]
    total_hours = weekly_hours * 4
    plan = []
    phases = [
        ("Week 1", 0.30, "Foundations and terminology"),
        ("Week 2", 0.30, "Guided practice and checkpoints"),
        ("Week 3", 0.20, "Applied labs and scenario work"),
        ("Week 4", 0.20, "Mock assessment and final review"),
    ]
    for week_name, ratio, theme in phases:
        hours = round(total_hours * ratio)
        primary_doc = docs[min(len(plan), max(len(docs) - 1, 0))]
        plan.append(
            {
                "week": week_name,
                "hours": max(hours, 1),
                "theme": theme,
                "focus": primary_doc["title"],
                "deliverable": f"Complete {primary_doc['doc_id']} and one practice exercise.",
            }
        )
    return plan


def build_engagement_plan(learner: dict) -> dict:
    meeting_load = learner["meeting_load"]
    if meeting_load == "High":
        cadence = "Two reminders per week"
        reminder_pattern = "Tuesday and Thursday, outside core meeting blocks"
    elif meeting_load == "Medium":
        cadence = "Three reminders per week"
        reminder_pattern = "Monday, Wednesday, and Friday in low-interruption windows"
    else:
        cadence = "Four short nudges per week"
        reminder_pattern = "Use lighter touch reminders around the learner's focus windows"

    return {
        "cadence": cadence,
        "reminder_pattern": reminder_pattern,
        "best_windows": learner["focus_windows"],
        "avoid_windows": "Peak meeting hours and late-afternoon crunch time",
    }


def build_engagement_report(learner: dict, engagement_plan: dict) -> str:
    return (
        f"For learner {learner['learner_id']} ({learner['role']}, {learner['certification']}), an effective engagement plan should follow these parameters:\n\n"
        f"- Cadence & Pattern: {engagement_plan['cadence']}.\n"
        f"- Timing: Use the low-interruption windows of {', '.join(engagement_plan['best_windows'])} to maximize focus.\n"
        f"- Avoid: {engagement_plan['avoid_windows']} should be avoided.\n"
        f"- Focus: Emphasize hands-on practice with identity and storage scenarios to address the learner’s risk area.\n"
        f"- Current Status: With a readiness of {learner['readiness']} and {learner['weekly_study_hours']} study hours per week, this cadence balances motivation and workload effectively."
    )


def build_assessment_pack(learner: dict, docs: list[dict]) -> dict:
    threshold = ROLE_REQUIREMENTS[learner["role"]]["pass_threshold"]
    readiness = learner["readiness"]
    pass_status = readiness >= threshold
    questions = []
    for idx, doc in enumerate(docs[:4], start=1):
        questions.append(
            {
                "question": f"Q{idx} [{doc['doc_id']}] How does {doc['title']} apply to the {learner['certification']} track?",
                "citation": doc["doc_id"],
            }
        )

    covered_skills = {skill for doc in docs for skill in doc["skills"]}
    gap_topics = [
        skill
        for skill in ROLE_REQUIREMENTS[learner["role"]]["required_skills"]
        if skill not in covered_skills
    ]

    return {
        "score": readiness,
        "threshold": threshold,
        "status": "Ready to advance" if pass_status else "Needs more preparation",
        "next_step": ROLE_REQUIREMENTS[learner["role"]]["next_step"] if pass_status else "Return to study plan with focused remediation.",
        "gap_topics": gap_topics,
        "questions": questions,
    }


def build_assessment_report(learner: dict, assessment_pack: dict, docs: list[dict]) -> str:
    lines = [
        f"Assessment Summary for Learner {learner['learner_id']} ({learner['role']}, {learner['certification']})",
        f"Score: {assessment_pack['score']}% (Threshold: {assessment_pack['threshold']}%)",
        f"Status: {assessment_pack['status']}",
        f"Next Step: {assessment_pack['next_step']}",
        "",
        "**Key Points and Recommendations**",
    ]
    for doc in docs:
        lines.append(f"- {doc['title']} [{doc['doc_id']}]: {doc['summary']}")
    if assessment_pack["gap_topics"]:
        lines.append("")
        lines.append("**Actionable Plan**")
        lines.append("- Prioritize hands-on labs and scenarios in identity management and Azure storage integrations.")
        lines.append("- Adjust weekly study time focusing on active practice rather than passive reading.")
        lines.append(f"- Utilize the designated focus windows for targeted remediation activities: {', '.join(learner['focus_windows'])}.")
        lines.append("- Monitor progress with periodic self-assessments aligned to the exam domains.")
    return "\n".join(lines)


def build_manager_insights(team_members: list[dict], learner: dict) -> dict:
    avg_readiness = round(mean(member["readiness"] for member in team_members), 1)
    at_risk = [member for member in team_members if member["readiness"] < ROLE_REQUIREMENTS[member["role"]]["pass_threshold"]]
    top_risk = sorted(team_members, key=lambda item: item["readiness"])[0]
    return {
        "team": learner["team"],
        "member_count": len(team_members),
        "average_readiness": avg_readiness,
        "at_risk_count": len(at_risk),
        "top_risk_learner": top_risk["learner_id"],
        "top_risk_reason": top_risk["risk"],
        "capacity_note": "Protect focus blocks around meetings for capacity-constrained learners.",
    }


def build_manager_report(team_members: list[dict], manager_insights: dict) -> str:
    lines = [
        f"Manager Insights Report for {manager_insights['team']}",
        f"Team Size: {manager_insights['member_count']} members",
        f"Average Readiness: {manager_insights['average_readiness']}%",
        f"At-Risk Learners: {manager_insights['at_risk_count']}",
        f"Highest Risk Learner: {manager_insights['top_risk_learner']} ({manager_insights['top_risk_reason']})",
        "",
        "Individual Readiness & Focus Recommendations",
        "| Learner ID | Role | Readiness % | Risk Area | Weekly Study Hours | Meeting Load | Ideal Focus Windows |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for member in team_members:
        lines.append(
            f"| {member['learner_id']} | {member['role']} | {member['readiness']} | {member['risk']} | {member['weekly_study_hours']} | {member['meeting_load']} | {', '.join(member['focus_windows'])} |"
        )
    lines.extend(
        [
            "",
            "**Tactical Recommendations**",
            "- Prioritize the lowest-readiness learner for targeted exercises and hands-on labs.",
            "- For medium and high meeting-load learners, protect focus blocks to maximize learning efficiency.",
            "- Use concise content and peer review to support learners close to readiness.",
            "",
            f"Capacity Note: {manager_insights['capacity_note']}",
        ]
    )
    return "\n".join(lines)


def maybe_refine_with_foundry(agent_label: str, local_markdown: str, context: dict) -> str:
    if not is_foundry_ready():
        return local_markdown

    try:
        prompt = (
            f"You are the {agent_label} in a Reasoning Agents enterprise learning system. "
            "Use only the synthetic context below and the connected Foundry knowledge base. "
            "Keep the answer concise, grounded, markdown-friendly, and preserve citations when the knowledge base provides them. "
            "Do not invent real people, organizations, or external facts.\n\n"
            f"Local draft:\n{local_markdown}\n\n"
            f"Synthetic context:\n{json.dumps(context, indent=2)}"
        )
        response = run_foundry_prompt(prompt)
        refined = getattr(response, "output_text", "") or ""
        return refined.strip() or local_markdown
    except Exception:
        return local_markdown


def run_foundry_prompt(prompt: str):
    """Send a prompt to the configured Foundry agent and return the raw response object."""
    project_client = get_project_client()
    runtime_client = project_client.get_openai_client(agent_name=AGENT_NAME)
    return runtime_client.responses.create(input=prompt)


def docs_table(docs: list[dict]) -> list[dict]:
    return [
        {
            "Document": f"{doc['doc_id']} - {doc['title']}",
            "Focus": ", ".join(doc["skills"]),
            "Why it matters": doc["summary"],
        }
        for doc in docs
    ]


selected_learner_id = st.sidebar.selectbox(
    "Synthetic learner profile",
    [learner["learner_id"] for learner in SYNTHETIC_LEARNERS],
    index=0,
)

use_foundry_narration = st.sidebar.toggle(
    "Use Foundry agent narration",
    value=is_foundry_ready(),
    disabled=not is_foundry_ready(),
)

st.sidebar.caption("Demo data policy")
st.sidebar.write("Synthetic only. No customer data, PII, or confidential material.")

with st.sidebar.expander("Foundry check", expanded=False):
    st.write("Use this to verify the agent returns grounded text and citations.")
    verification_prompt = st.text_area(
        "Test prompt",
        value="Return a short summary of the top certification resources and include citations if available.",
        height=120,
    )
    if st.button("Run Foundry check"):
        if not is_foundry_ready():
            st.error("Set AZURE_AI_PROJECT_ENDPOINT and AZURE_AI_AGENT_NAME first.")
        else:
            try:
                verification_response = run_foundry_prompt(verification_prompt)
                verification_text = getattr(verification_response, "output_text", "") or "No text was returned."
                st.success("Foundry check complete")
                st.text_area("Response", value=verification_text, height=220)
            except Exception as exc:
                st.error("Foundry check failed")
                st.text_area("Raw Exception Message", value=str(exc), height=120)

if selected_learner_id is None:
    st.error("Please select a synthetic learner profile.")
    st.stop()

learner_id = str(selected_learner_id)
learner = get_learner(learner_id)
role_requirements = ROLE_REQUIREMENTS[learner["role"]]
curated_docs = curate_learning_paths(learner)
study_plan = build_study_plan(learner, curated_docs)
engagement_plan = build_engagement_plan(learner)
assessment_pack = build_assessment_pack(learner, curated_docs)
manager_team_members = get_team_members(learner["team"])
manager_insights = build_manager_insights(manager_team_members, learner)

header_cols = st.columns(4)
header_cols[0].metric("Learner", learner["learner_id"])
header_cols[1].metric("Role", learner["role"])
header_cols[2].metric("Readiness", f"{learner['readiness']}%")
header_cols[3].metric("Weekly study", f"{learner['weekly_study_hours']}h")

st.markdown("### Synthetic Learner Snapshot")
snapshot_cols = st.columns(3)
snapshot_cols[0].write(f"**Team:** {learner['team']}")
snapshot_cols[0].write(f"**Certification:** {learner['certification']}")
snapshot_cols[1].write(f"**Meeting load:** {learner['meeting_load']}")
snapshot_cols[1].write(f"**Focus windows:** {', '.join(learner['focus_windows'])}")
snapshot_cols[2].write(f"**Risk note:** {learner['risk']}")
snapshot_cols[2].write(f"**Pass threshold:** {role_requirements['pass_threshold']}%")

st.markdown("### 1. Learning Path Curator")
learning_summary = build_learning_path_report(learner, curated_docs, role_requirements)
learning_context = {
    "learner": learner,
    "role_requirements": role_requirements,
    "curated_docs": curated_docs,
}
learning_output = maybe_refine_with_foundry("Learning Path Curator", learning_summary, learning_context) if use_foundry_narration else learning_summary
st.markdown(learning_output)
st.table(docs_table(curated_docs))

st.markdown("### 2. Study Plan Generator")
study_week_lines = [
    f"- **{week['week']}**: {week['theme']} ({week['hours']} hours). Focus: {week['focus']}. Deliverable: {week['deliverable']}"
    for week in study_plan
]
study_summary = (
    f"Here is a tailored 4-week study plan for the {learner['role']} preparing for {learner['certification']}, "
    f"aligned with the learner's profile and readiness:\n\n"
    f"{chr(10).join(study_week_lines)}\n\n"
    f"Scheduling Tips:\n"
    f"- Utilize learner's focus windows ({', '.join(learner['focus_windows'])}) for concentrated study blocks.\n"
    f"- Weekly study hours are {learner['weekly_study_hours']}; slightly extend to 7 hours in Weeks 1 & 2 to prioritize hands-on practice.\n"
    f"- Balance meeting load and study with {learner['meeting_load'].lower()} flexibility."
)
study_context = {
    "learner": learner,
    "study_plan": study_plan,
    "knowledge_base": curated_docs,
}
study_output = maybe_refine_with_foundry("Study Plan Generator", study_summary, study_context) if use_foundry_narration else study_summary
st.markdown(study_output)

st.markdown("### 3. Engagement Agent")
engagement_summary = (
    f"For learner {learner['learner_id']} ({learner['role']}, {learner['certification']}), an effective engagement plan should follow these parameters:\n\n"
    f"- Cadence & Pattern: {engagement_plan['cadence']}.\n"
    f"- Timing: Use the low-interruption windows of {', '.join(engagement_plan['best_windows'])} to maximize focus.\n"
    f"- Avoid: {engagement_plan['avoid_windows']} should be avoided.\n"
    f"- Focus: Emphasize hands-on practice with identity and storage scenarios to address the learner’s risk area.\n"
    f"- Current Status: With a readiness of {learner['readiness']} and {learner['weekly_study_hours']} study hours per week, this cadence balances motivation and workload effectively."
)
engagement_context = {
    "learner": learner,
    "engagement_plan": engagement_plan,
}
engagement_output = maybe_refine_with_foundry("Engagement Agent", engagement_summary, engagement_context) if use_foundry_narration else engagement_summary
st.markdown(engagement_output)

st.markdown("### 4. Assessment Agent")
assessment_summary = build_assessment_report(learner, assessment_pack, curated_docs)
assessment_context = {
    "learner": learner,
    "assessment_pack": assessment_pack,
    "curated_docs": curated_docs,
}
assessment_output = maybe_refine_with_foundry("Assessment Agent", assessment_summary, assessment_context) if use_foundry_narration else assessment_summary
st.markdown(assessment_output)
for question in assessment_pack["questions"]:
    st.write(f"- {question['question']}  \n  Citation: `{question['citation']}`")

st.markdown("### 5. Manager Insights Agent")
manager_summary = build_manager_report(manager_team_members, manager_insights)
manager_context = {
    "team_members": manager_team_members,
    "manager_insights": manager_insights,
}
manager_output = maybe_refine_with_foundry("Manager Insights Agent", manager_summary, manager_context) if use_foundry_narration else manager_summary
st.markdown(manager_output)

st.markdown("### Orchestration Result")
if assessment_pack["score"] >= assessment_pack["threshold"]:
    st.success(f"Ready for the next step: {role_requirements['next_step']}")
else:
    st.warning("Learner should loop back into preparation with focused remediation.")

st.caption(
    "Microsoft IQ mapping in this starter is represented by synthetic work, knowledge, and semantic signals. "
    "Connect real Foundry IQ, Work IQ, or Fabric IQ sources only if your challenge setup explicitly provides them."
)
