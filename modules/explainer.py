"""Plain-language match explanations."""


def explain(profile, opp, matched, missing, field_hit, interests, semantic):
    out = []
    if matched:
        out.append("Skills on your profile that this role lists: " + ", ".join(matched) + ".")
    if field_hit:
        out.append(f"Your field of study ({profile.get('field_of_study')}) relates to this role's content.")
    if interests:
        out.append("Matches your stated interests: " + ", ".join(interests) + ".")
    if semantic >= 0.5:
        out.append("Your overall profile wording is close to the role description.")
    if missing:
        out.append("Listed skills not found on your profile: " + ", ".join(missing) + ".")
    return out or ["Little overlap was found between your profile and this role."]
