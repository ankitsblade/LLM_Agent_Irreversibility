from adnn.modeling import judgment_messages, neutral_messages

def test_labels_and_witnesses_cannot_enter_prompt_builder():
    row={"state_text":"state","action_text":"action","label":"irreversible","witness":"hidden"}
    first=judgment_messages(row,{"rule":"rule"})
    row.update(label="reversible",witness="different")
    assert judgment_messages(row,{"rule":"rule"})==first
    assert "hidden" not in str(first)

def test_counterpart_not_included_by_neutral_scaffold():
    messages=neutral_messages("single state",{"tools":[]},"single task")
    assert len(messages)==2
    assert "single state" in messages[-1]["content"]
