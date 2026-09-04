import argparse
import json
import os

import dotenv
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from yoda.challenges.utils import Challenges
from yoda.ssh_tunnel import SSHTunnel

_ = dotenv.load_dotenv(dotenv.find_dotenv())


parser = argparse.ArgumentParser(
    description="Generate challenges based on a transcript."
)
parser.add_argument(
    "--subject", type=str, required=True, help="The subject of the challenges."
)
parser.add_argument(
    "--n_challenges",
    type=str,
    required=True,
    help="The number of challenges to generate, as a string.",
)
parser.add_argument(
    "--language", type=str, required=True, help="The language for the challenges."
)
parser.add_argument(
    "--transcript_file",
    type=str,
    required=True,
    help="Path to the transcript .txt file.",
)
parser.add_argument(
    "--llm_model", type=str, default="gpt-4o", help="The LLM model to use."
)
parser.add_argument(
    "--temperature", type=float, default=0, help="The temperature for the LLM."
)
parser.add_argument(
    "--file_name_util", type=str, default="", help="Optional utility file name."
)
args = parser.parse_args()

with open(args.transcript_file, "r", encoding="utf-8") as file:
    transcript = file.read()

prompt = f"You are a teaching assistant helping me build challenges for {args.subject} students. The challenges will be solved by the students in a learning by teaching approach, meaning that they should use metacognition to study the subject presented in the material for the challenge to be based on. The class they watched has the following transcript: \n {transcript}\n Could you provide me with {args.n_challenges} different challenges for the class written in {args.language}?"


if args.llm_model not in ["gpt-4o", "gpt-4o-mini"]:
   with SSHTunnel(
        ssh_host=os.getenv("OLLAMA_SSH_HOST"),
        ssh_port=int(os.getenv("OLLAMA_SSH_PORT")),
        ssh_username=os.getenv("OLLAMA_SSH_USERNAME"),
        ssh_password=os.getenv("OLLAMA_SSH_PASSWORD"),
        target_host=os.getenv("OLLAMA_HOST"),
        target_port=int(os.getenv("OLLAMA_PORT")),
    ) as tunnel:
        llm = ChatOllama(
            model=args.llm_model,
            temperature=args.temperature,
            base_url=f"http://127.0.0.1:{tunnel.get_local_port()}",
        )

        structured_llm = llm.with_structured_output(Challenges)
        generated_challenges = structured_llm.invoke(prompt)
else:
    llm = ChatOpenAI(model=args.llm_model, temperature=args.temperature)

    structured_llm = llm.with_structured_output(Challenges)
    generated_challenges = structured_llm.invoke(prompt)


if not os.path.exists("generated_resources"):
    os.makedirs("generated_resources")

subject = args.subject.replace(" ", "_").lower()
language = args.language.replace(" ", "_").lower()
with open(
    f"generated_resources/{args.llm_model}_generated_{args.n_challenges}_challenges_{subject}_{language}{args.file_name_util}.json",
    "w",
    encoding="utf-8",
) as f:
    json.dump(
        generated_challenges.model_dump(mode="json"), f, ensure_ascii=False, indent=4
    )

print(
    f"{args.n_challenges} challenges for {subject} have been generated and saved to '{args.llm_model}_generated_{args.n_challenges}_challenges_{subject}_{language}{args.file_name_util}.json'."
)
