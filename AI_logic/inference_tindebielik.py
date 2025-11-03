from unsloth import FastLanguageModel
import os


current_dir = os.path.dirname(os.path.realpath(__file__))
with open(f'{current_dir}/prompts/writer_tindebielik.prompt', 'r') as file:
    prompt_template = file.read()

parent_dir = os.path.abspath(os.path.join(current_dir, os.pardir))
model, tokenizer = FastLanguageModel.from_pretrained(f"{parent_dir}/tindebielik_lora")


def inference_tindebielik(messages, rule):
    prompt = prompt_template.format(tindebielik_rule = rule, messages = messages)
    prompt_chat_template = [{"role": "user", "content": prompt}]
    prompt = tokenizer.apply_chat_template(prompt_chat_template, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    outputs = model.generate(**inputs, max_new_tokens=300, use_cache=True, eos_token_id=tokenizer.eos_token_id)#, temperature=0.5, do_sample=True)
    # returning generated output only
    response = tokenizer.batch_decode(outputs[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
    messages = eval(response)
    return messages


if __name__ == "__main__":
    rule = "Kontynuuj flirtowanie."
    messages1 = """You: Hi my sweet girl
You: Your kitty has adorable eyes
You: Shall we build a cat breeding farm together and spend the rest of our lives with our fluffy family?
Girl: Hi Grzegorz!
Girl: Thanks, that’s a kitty named Mała (“Little One”)
Girl: Haha, not a bad idea 😀
Girl: It would definitely be interesting
Girl: Also — your profile photo is great"""
    messages2 = """You: Hey Nicol, are you the one who rescues dogs? 🐶 Maybe you could also help my ego—it’s kind of sick too… 😅 But careful, I’m more mischievous than any Yorkie in the world. 🤭
Girl: Those little piggies look tempting too
Girl: Are you as indestructible as a Yorkie?
You: Nah, come on, I can’t compare myself to Yorkies
You: Anyway, if I wanted to get myself a new Yorkie, I’d have to go to America, right?
Girl: True
Girl: Why is your ego sick?
Girl: What’s wrong with it?
"""

    print(inference_tindebielik(messages2, rule))
