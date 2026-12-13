from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

model_path = Path(__file__).resolve().parent / "static"
if not torch.cuda.is_available():
    raise RuntimeError("CUDA is unavailable. Check the NVIDIA driver and PyTorch installation.")

tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)

summarizer = AutoModelForSeq2SeqLM.from_pretrained(
    model_path,
    local_files_only=True,
).to("cuda").eval()

max_chunk_size = 950


if __name__ == "__main__":
     #Fictional news article for checking summary accuracy and compression.
    ARTICLE = """
    Riverton's city council voted unanimously on Tuesday to expand its electric
    bus network after a six-month pilot reduced fuel costs and improved service
    reliability. The approved plan will replace 40 diesel buses with electric
    vehicles over the next two years and install charging equipment at two depots.
    The first 15 buses are expected to enter service in September, with the rest
    arriving in stages through the following year.

    The project has a budget of $32 million. A national clean transportation grant
    will cover $20 million, while the city will contribute the remaining $12 million
    from its existing transport improvement fund. Officials said the purchase would
    not require an increase in passenger fares. The contract includes vehicles,
    charging stations, maintenance equipment, and training for drivers and mechanics.

    During the pilot, eight electric buses operated on three routes serving the
    hospital, university, and central railway station. According to the transport
    department, those buses traveled a combined 180,000 kilometers and used 28 percent
    less energy per kilometer than the diesel vehicles they replaced. Maintenance
    costs were also lower, although officials cautioned that six months of data was
    not enough to predict long-term battery replacement expenses.

    Passengers surveyed during the trial praised the quieter rides and smoother
    acceleration. Some residents, however, complained that buses were still crowded
    during the morning rush. Transport director Maya Chen said electrification alone
    would not solve overcrowding. The city will therefore increase departures on the
    two busiest routes from every 20 minutes to every 12 minutes during peak hours.
    That timetable change will begin in October, after additional drivers complete
    their training.

    The pilot also exposed problems during a week of freezing weather. Battery range
    fell by approximately 18 percent when heaters were running continuously, forcing
    the operator to adjust charging schedules. The expanded fleet will use overnight
    charging at the depots, with reserve vehicles available for unusually cold days.
    An independent engineering review concluded that the proposed charging capacity
    would be sufficient if the city followed the revised operating schedule.

    Local business groups welcomed the investment but asked the council to limit
    construction disruption near the eastern depot. Work there will take place mainly
    on weekends, and an access road will remain open for deliveries. Construction is
    scheduled to start in June and finish before the first buses arrive.

    The council requested quarterly public reports on reliability, operating costs,
    passenger numbers, and battery performance. A decision on replacing the remaining
    diesel fleet will be made after a full year of results from the expanded service.
    Officials emphasized that no further vehicle purchases have yet been approved.
    """
    inputs = tokenizer(
        ARTICLE,
        return_tensors="pt",
        truncation=True,
        max_length=1024,
    ).to("cuda")

    with torch.inference_mode():
        output = summarizer.generate(
            **inputs,
            max_new_tokens=100,
            min_length=0,
            num_beams=1,
            do_sample=False,
        )
        
    print(tokenizer.decode(output[0], skip_special_tokens=True))
