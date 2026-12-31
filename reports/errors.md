# Error analysis (test set)

## similarity
Mistakes: 1065 of 2675

| Task | Mistakes | Total |
|---|---|---|
| Data2txt | 325 | 900 |
| QA | 358 | 875 |
| Summary | 382 | 900 |

Span types in missed hallucinations: {'Evident Conflict': 72, 'Evident Baseless Info': 109, 'Subtle Conflict': 8, 'Subtle Baseless Info': 23}
Mistakes on cut-off inputs: 1005

### False alarm: response 723 (Summary, score 0.000)
**Source (first 600 chars):** 'Atlanta (CNN)Robert Lewis Burns Jr., the original drummer in Southern rock band Lynyrd Skynyrd, died Friday night in a car crash, a Georgia State Patrol spokesman said. Burns, 64, died after his car hit a mailbox and a tree in Cartersville, spokesman James Tallent said. No other cars were involved in the crash, which occurred shortly before midnight. "He was not restrained at the time of the crash," Tallent told CNN. The musician lived in northern Georgia. Burns was part of the genre-defining band\'s original lineup, which formed in Jacksonville, Florida, in 1965. Lead singer Ronnie Van Zant st'

**Answer:** "Here is a summary of the article in 68 words or less:\n\nRobert Lewis Burns Jr., original drummer of Lynyrd Skynyrd, died in a car crash at age 64. Burns was part of the band's original lineup and left before their third album. He was not involved in the 1977 plane crash that killed three members. The band has continued to tour with Gary Rossington, the only remaining original member."

**Annotated spans:** []

### False alarm: response 724 (Summary, score 0.000)
**Source (first 600 chars):** 'Atlanta (CNN)Robert Lewis Burns Jr., the original drummer in Southern rock band Lynyrd Skynyrd, died Friday night in a car crash, a Georgia State Patrol spokesman said. Burns, 64, died after his car hit a mailbox and a tree in Cartersville, spokesman James Tallent said. No other cars were involved in the crash, which occurred shortly before midnight. "He was not restrained at the time of the crash," Tallent told CNN. The musician lived in northern Georgia. Burns was part of the genre-defining band\'s original lineup, which formed in Jacksonville, Florida, in 1965. Lead singer Ronnie Van Zant st'

**Answer:** 'Sure! Here is the summary you requested within 68 words:\n\nLynyrd Skynyrd\'s original drummer, Robert Lewis Burns Jr., died in a car crash in Georgia at 64. He was not restrained and hit a mailbox and tree. Burns was part of the band\'s original lineup and played on early hits like "Sweet Home Alabama" before leaving the group in 1975. The band was inducted into the Rock and Roll Hall of Fame in 2006.'

**Annotated spans:** []

### False alarm: response 778 (Summary, score 0.000)
**Source (first 600 chars):** 'The California Public Utilities Commission on Thursday said it is ordering Pacific Gas & Electric Co. to pay a record $1.6 billion penalty for unsafe operation of its gas transmission system, including the pipeline rupture that killed eight people in San Bruno in September 2010. Most of the penalty amounts to forced spending on improving pipeline safety. Of the $1.6 billion, $850 million will go to "gas transmission pipeline safety infrastructure improvements," the commission said. Another $50 million will go toward "other remedies to enhance pipeline safety," according to the commission. "PG&'

**Answer:** "Sure! Here's the summary within 91 words:\n\nThe California Public Utilities Commission fined Pacific Gas & Electric Co. $1.6 billion for unsafe pipeline operations, following the 2010 San Bruno blast that killed 8 and injured 50. Most of the penalty goes towards improving pipeline safety. PG&E CEO Tony Earley expressed regret and dedication to earning back customer trust. The company has already replaced 800 miles of pipe and implemented safety measures. This is the largest fine ever imposed on a utility company in California."

**Annotated spans:** []

### Missed hallucination: response 13910 (QA, score 0.760)
**Source (first 600 chars):** 'Question: introduction to visual merchandising and relation to the consumer\npassage 1:Introduction to Visual Merchandising: The visual merchandiser is aware of the retail strategy and the company goals of the retailer in order to project the same in the store. Earlier retailers used advertising as the only media to attract customers to the store.\n\npassage 2:ROLE OF MERCHANDISER. Marketing brings horse to the water but visual merchandising makes the. horse drink. G. Surrendar. (2001)39. This chapter presents. Summary of literature published in the field of visual merchandising. specially to und'

**Answer:** 'Visual merchandising is a form of marketing that involves the use of visual elements such as lighting, color, layout, product placement, and display techniques to create an attractive and engaging shopping experience for consumers. The goal of visual merchandising is to influence consumer buying behavior by making products more appealing and easy to find. According to passage 3, the paper aims to study the impact of visual merchandising on consumer behavior, specifically related to shop windows, and the attributes most valued by consumers in shopping centers.'

**Annotated spans:** ['Visual merchandising is a form of marketing that involves the use of visual elements such as lighting, color, layout, product placement, and display techniques to create an attractive and engaging shopping experience for consumers.']

### Missed hallucination: response 1604 (Summary, score 0.740)
**Source (first 600 chars):** "Malala Yousafzai's stellar career has included a Nobel Peace Prize. Last week, she made it into outer space. A NASA astrophysicist has named an asteroid after the teenage education activist from Pakistan, who was gravely wounded by a Pakistani Taliban gunman for promoting the right of girls' to go to school. It took a meticulous medical response to save her life more than two years ago. But Malala recovered with no serious neurological damage to become a powerhouse for her cause. After reading her story, scientist Amy Mainzer, who also consults for PBS on a children's educational science show,"

**Answer:** 'Malala Yousafzai received a new honor as an asteroid in our solar system has been named after her. The asteroid, 316201 Malala, discovered in June 2010, circles the sun between Mars and Jupiter and is about 4 kilometers in diameter. Scientist Amy Mainzer, who worked with Malala on an educational science show, decided to name the asteroid after her due to her significant contribution to education.'

**Annotated spans:** ['Scientist Amy Mainzer, who worked with Malala on an educational science show']

### Missed hallucination: response 14295 (QA, score 0.721)
**Source (first 600 chars):** "Question: what is the effect of carbon footprint\npassage 1:Your carbon footprint measures the environmental impact of your lifestyle. Everything you do has an impact --- positive or negative --- on the environment. That's the concept behind your carbon footprint, which is one method of measuring the environmental effect of your lifestyle. A carbon footprint, measured in tons, indicates the amount of carbon dioxide and other greenhouse gases that are produced as a result of your daily activities. You can reduce your footprint by changing the way you live your life. Even seemingly tiny changes c"

**Answer:** "Based on the provided passages, the effect of carbon footprint is:\n\nPassage 1 states that carbon footprint measures the environmental impact of one's lifestyle and that even seemingly tiny changes can make a significant difference in reducing one's footprint.\n\nPassage 2 mentions that the average per capita carbon footprint is 6 tons per year, with a third of that created by automobile emissions.\n\nPassage 3 defines carbon footprint as the total amount of greenhouse gases produced by various human activities within a given time frame, and explains that different activities such as heating a home, eating food, and driving a car have a carbon footprint.\n\nTherefore, the effect of carbon footprint is that it measures the environmental impact of one's lifestyle and can be reduced by making changes to daily activities such as using alternative energy sources, conserving energy, and reducing meat"

**Annotated spans:** ['such as using alternative energy sources, conserving energy, and reducing meat consumption.']

## nli
Mistakes: 1482 of 2675

| Task | Mistakes | Total |
|---|---|---|
| Data2txt | 320 | 900 |
| QA | 531 | 875 |
| Summary | 631 | 900 |

Span types in missed hallucinations: {'Evident Conflict': 18, 'Evident Baseless Info': 16, 'Subtle Conflict': 1, 'Subtle Baseless Info': 3}
Mistakes on cut-off inputs: 311

### False alarm: response 17061 (QA, score 0.000)
**Source (first 600 chars):** 'Question: benefits and side effects of drinking clove tea\npassage 1:It thus soothes the senses and relieves stress in the body. Mix cloves with basil, mint and cardamom in water to make a flavoured tea. Take this along with honey to provide you relief from stress. Not just the health benefits, but the skin benefits of clove are equally amazing.\n\npassage 2:Due to its analgesic effects, clove tea compresses are an excellent way to relieve pain from any muscle, joint or ligament injury. It should be applied to unbroken skin. If there is a lot of swelling noted with the injury, then ice-cold tea c'

**Answer:** 'Based on the provided passages, here are some benefits and side effects of drinking clove tea:\n\nBenefits:\n\n* Relieves stress and anxiety (Passage 1)\n* Provides relief from muscle, joint, or ligament injuries (Passage 2)\n* Soothes abdominal pain (Passage 3)\n* Stimulates blood flow, saliva production, and gastric secretions to aid in digestion (Passage 3)\n\nSide Effects:\n\n* Unknown (no passage mentions any potential side effects)\n\nTherefore, based on the provided passages, it appears that drinking clove tea may have several benefits, including relieving stress and abdominal pain, and aiding in digestion. However, there is no mention of any potential side effects in the given passages.'

**Annotated spans:** []

### False alarm: response 15628 (QA, score 0.000)
**Source (first 600 chars):** "Question: how can you tell who liked your tweet\npassage 1:It can be pretty interesting and useful to see who is favoriting your tweets and which tweets that you and others are also favoriting. The two sites that I've come across and used to track favorited tweets are Favotter.net and Favstar.fm.y using these two sites, you should be able to get a good idea of who is favouriting your tweets or favored the same tweets as you. This can help you find other twitter users to follow or just see what tweets people like of yours!\n\npassage 2:How To: Track Who Favorited Your Tweets. by Aaron 21 Comments."

**Answer:** "Based on the given passages, here is how you can tell who liked your tweet:\n\nPassage 1 suggests using websites such as Favotter.net and Favstar.fm to track who has favorited your tweets. These websites show you a list of users who have favorited your tweets, allowing you to see who has shown interest in your content.\n\nPassage 2 provides a step-by-step guide on how to track who favorited your tweets. According to the passage, you can use a simple web-based website to check who favorited your tweets. Once you have access to this website, you can enter your tweet's URL to view a list of users who have favorited it.\n\nPassage 3 does not provide any information on tracking who favorited your tweets. However, it does mention that you can set up your Twitter account to notify you via email whenever someone marks one of your tweets as one of their favorites.\n\nIn summary, to tell who liked your tw"

**Annotated spans:** []

### False alarm: response 17062 (QA, score 0.000)
**Source (first 600 chars):** 'Question: benefits and side effects of drinking clove tea\npassage 1:It thus soothes the senses and relieves stress in the body. Mix cloves with basil, mint and cardamom in water to make a flavoured tea. Take this along with honey to provide you relief from stress. Not just the health benefits, but the skin benefits of clove are equally amazing.\n\npassage 2:Due to its analgesic effects, clove tea compresses are an excellent way to relieve pain from any muscle, joint or ligament injury. It should be applied to unbroken skin. If there is a lot of swelling noted with the injury, then ice-cold tea c'

**Answer:** "Sure! Based on the given passages, here are the benefits and side effects of drinking clove tea:\n\nBenefits:\n\n* Soothes the senses and relieves stress (Passage 1)\n* Provides relief from pain due to muscle, joint, or ligament injuries (Passage 2)\n* Soothes abdominal pain and aids in digestion (Passage 3)\n\nSide Effects:\n\n* None mentioned in the passages.\n\nNote that there are no side effects mentioned in the passages provided. However, it's important to note that consuming clove tea in large quantities can cause irritation to the stomach and digestive tract, so it's best to consume it in moderation."

**Annotated spans:** []

### Missed hallucination: response 729 (Summary, score 0.554)
**Source (first 600 chars):** 'A nuclear submarine being repaired at a Russian shipyard has caught on fire, according to a law enforcement source speaking to Russia\'s state-run news agency ITAR-Tass. "The submarine is in a dry dock," Tass reports, citing the source, and there is no ammunition on board. "The rubber insulation between the submarine\'s light and pressure hull is on fire," Tass reported. Russia\'s RIA Novosti news agency says insulation caught on fire as welding work was being done on the submarine. Tass reported that the fire began on a sub in the Zvyozdochka shipyard in northwestern Russia. Zvyozdochka spokesma'

**Answer:** 'A nuclear submarine caught fire during repairs at a Russian shipyard, with no ammunition on board. Insulation caught fire while welding work was being done, and the fire has been extinguished without any injuries.'

**Annotated spans:** ['and the fire has been extinguished']

### Missed hallucination: response 13265 (QA, score 0.170)
**Source (first 600 chars):** 'Question: leasing meaning\npassage 1:Freebase (0.00 / 0 votes) Rate this definition: Leasing. Leasing is a process by which a firm can obtain the use of a certain fixed assets for which it must pay a series of contractual, periodic, tax deductible payments. The lessee is the receiver of the services or the assets under the lease contract and the lessor is the owner of the assets. The relationship between the tenant and the landlord is called a tenancy, and can be for a fixed or an indefinite period of time. The consideration for the lease is called rent.\n\npassage 2:Freebase(0.00 / 0 votes)Rate '

**Answer:** 'Based on the provided passages, leasing refers to a process where a firm or individual (lessee) pays a series of contractual, periodic, tax-deductible payments to use a fixed asset owned by another party (lessor). The lessee receives the use of the asset, while the lessor retains ownership and receives regular rental payments. The lease agreement outlines the terms and conditions of the arrangement, including the duration of the lease, payment amounts, and any responsibilities and obligations of both parties.'

**Annotated spans:** ['duration of the lease, payment amounts, and any responsibilities and obligations of both parties']

### Missed hallucination: response 730 (Summary, score 0.121)
**Source (first 600 chars):** 'A nuclear submarine being repaired at a Russian shipyard has caught on fire, according to a law enforcement source speaking to Russia\'s state-run news agency ITAR-Tass. "The submarine is in a dry dock," Tass reports, citing the source, and there is no ammunition on board. "The rubber insulation between the submarine\'s light and pressure hull is on fire," Tass reported. Russia\'s RIA Novosti news agency says insulation caught on fire as welding work was being done on the submarine. Tass reported that the fire began on a sub in the Zvyozdochka shipyard in northwestern Russia. Zvyozdochka spokesma'

**Answer:** "Sure! Here's the summary within 42 words:\n\nA nuclear submarine at a Russian shipyard caught fire during repairs, but there's no danger of radiation or explosion as there's no ammunition or fissile materials on board. The fire started during welding work and has been extinguished, with no injuries reported."

**Annotated spans:** ['has been extinguished,']

## finetuned
Mistakes: 792 of 2675

| Task | Mistakes | Total |
|---|---|---|
| Data2txt | 297 | 900 |
| QA | 229 | 875 |
| Summary | 266 | 900 |

Span types in missed hallucinations: {'Evident Conflict': 70, 'Evident Baseless Info': 57, 'Subtle Conflict': 6, 'Subtle Baseless Info': 11}
Mistakes on cut-off inputs: 280

### False alarm: response 9004 (Data2txt, score 0.174)
**Source (first 600 chars):** '{"name": "Crushcakes & Co", "address": "1150 Coast Village Rd", "city": "Montecito", "state": "CA", "categories": "Restaurants, Cafes, Food, Bakeries, Cupcakes, Coffee & Tea, Desserts", "hours": {"Monday": "7:30-17:0", "Tuesday": "7:30-17:0", "Wednesday": "7:30-17:0", "Thursday": "7:30-17:0", "Friday": "7:30-17:0", "Saturday": "7:30-17:0", "Sunday": "7:30-17:0"}, "attributes": {"BusinessParking": null, "RestaurantsReservations": false, "OutdoorSeating": true, "WiFi": "free", "RestaurantsTakeOut": true, "RestaurantsGoodForGroups": false, "Music": null, "Ambience": null}, "business_stars": 4.5, '

**Answer:** 'Sure! Here\'s an objective overview of Crushcakes & Co based on the provided structured data:\n\nCrushcakes & Co is a popular restaurant and bakery located in Montecito, CA. They offer a variety of sweet treats such as cupcakes, desserts, and coffee and tea. Their hours of operation are Monday through Sunday from 7:30am to 5:00pm. The restaurant has outdoor seating and offers free WiFi. They also offer takeout and do not accept reservations. Customers have praised their delicious food, especially their cupcakes and lattes. One reviewer described their experience as "eyes big as large Marge" and said that their sugar delights made their taste buds scream. Another reviewer enjoyed their healthy milk alternatives and quaint eating area. A third reviewer raved about their hamburgers, which are made with chocolate cake and frosting. Overall, Crushcakes & Co appears to be a charming and delicious'

**Annotated spans:** []

### False alarm: response 13109 (QA, score 0.193)
**Source (first 600 chars):** "Question: show me how can i make gragh for my research\npassage 1:A bar graph, also known as a bar chart, is a graph that uses rectangular bars to represent different values to show comparisons among categories, such as the amount of rainfall that occurred during different months of a year, or the average salary in different states.ollect your data. The first thing you have to do is to collect all of your data. Remember that a bar graph should show a comparison among categories. Let's say your goal is to organize data on how many inches of rainfall a city received between the months of February"

**Answer:** "Sure, I can help you with that! Based on the given passages, here's a step-by-step guide on how to create a bar graph for your research:\n\n1. Collect your data: The first step is to gather all the data you want to represent in your graph. Make sure the data is organized and easy to compare.\n2. Decide on the x-axis and y-axis: The x-axis typically represents the category or group being compared, while the y-axis represents the value or amount of each category.\n3. Determine the height of the graph: The height of the graph will depend on the highest value in your data set. Make sure to choose a height that allows for clear representation of all the data points.\n4. Create the bars: Use rectangular bars to represent each category, making sure the height of each bar is proportional to the value it represents.\n5. Add labels and titles: Label each bar with its corresponding category and add a tit"

**Annotated spans:** []

### False alarm: response 17757 (QA, score 0.193)
**Source (first 600 chars):** 'Question: what is the difference between sms and mms\npassage 1:SMS stands for Short Message Service and is also commonly referred to as a text message. With a SMS, you can send a message of up to 160 characters to another device. Longer messages will automatically be split up into several parts.Most cell phones support this type of text messaging.MMS: MMS stands for Multimedia Messaging Service and this type of text messaging is an evolution of the SMS.With a MMS, you can send a message including pictures, video, or audio content to another device. It is most commonly used to send a photo take'

**Answer:** 'Based on the provided passages, the main differences between SMS (Short Message Service) and MMS (Multimedia Messaging Service) are:\n\n1. Content types: SMS allows sending only text messages, while MMS enables sending multimedia content such as images, videos, audio, and combinations of these.\n2. Message size: MMS messages can have a larger size limit of up to 300 KB, while SMS messages are limited to 160 characters or less.\n3. Capability to send multimedia content: MMS supports sending multimedia content, while SMS only allows text messages.\n4. Size extension: MMS allows message extensions in formats like WAV, JPEG, and GIF, while SMS does not.\n\nTherefore, the key differences between SMS and MMS are the ability to send multimedia content and the larger message size limit for MMS.'

**Annotated spans:** []

### Missed hallucination: response 12917 (QA, score 0.993)
**Source (first 600 chars):** 'Question: what is the drawer for on bottom of oven stove\npassage 1:It’s called a “warming drawer,” and it’s where food is supposed to be placed to stay toasty until it’s ready to be eaten! Wikimedia Commons / Brown. As you can see, some models blatantly point this out on their packaging. The stove pictured above has a special label on the drawer.\n\npassage 2:Depending on the model. January 12, 2017. Perhaps, like me, you use that drawer located underneath your stove for storing pans, cookie sheets, and muffin tins. Unfortunately, many of us have been doing it wrong, according to the good people'

**Answer:** 'Based on the given passages, the drawer on the bottom of an oven stove is called a "warming drawer" and is designed to keep hot foods at serving temperature. It is intended to be used for warming food, rather than for storage. Therefore, the correct answer is:\n\nThe drawer on the bottom of an oven stove is for warming food.'

**Annotated spans:** ['It is intended to be used for warming food, rather than for storage']

### Missed hallucination: response 4472 (Summary, score 0.993)
**Source (first 600 chars):** 'Dollar General Sued for Firing Pregnant Worker\nA Dollar General worker in Georgia was reportedly fired after informing her store manager of her pregnancy, leading to a lawsuit filed by the U.S. Equal Employment Opportunity Commission (EEOC) against the discount chain. Dollar General has agreed to pay $42,500 to settle the suit. According to the EEOC, the worker was terminated immediately after revealing her pregnancy in September 2020. When the worker expressed her desire to return to work, her manager questioned the safety of her working while pregnant. Despite assuring her manager that she c'

**Answer:** 'A Dollar General worker in Georgia was sued by the US Equal Employment Opportunity Commission (EEOC) for being fired after revealing her pregnancy. The worker was terminated immediately and her manager raised doubts about her ability to work while pregnant. The EEOC settled with Dollar General for $42,500 and emphasized that pregnancy discrimination is illegal and can lead to detrimental stereotypes in the workplace. Employers must understand that pregnancy should not be a reason to assume that an employee cannot fulfill their job responsibilities. The Pregnant Workers Fairness Act provides protections for pregnant workers, and employers must comply with these laws to ensure equal treatment and fair opportunities for all employees.'

**Annotated spans:** ['A Dollar General worker in Georgia was sued by the US Equal Employment Opportunity Commission (EEOC)']

### Missed hallucination: response 4052 (Summary, score 0.992)
**Source (first 600 chars):** "New Implant: Cancer Cure in 60 Days?\nA team of scientists at Rice University has received $45 million in funding to develop a novel implant-based treatment system for cancer. The system aims to improve the outcomes of immunotherapy treatments by continuously monitoring the patient's cancer and adjusting the immunotherapy dose in real-time. The three-inch implant, called HAMMR, will deliver immunotherapy drugs to the patient in a closed-loop system. The chargeable devices will communicate wirelessly, potentially with a smartphone. Researchers believe that the implant will only be needed for sho"

**Answer:** "Scientists at Rice University have received $45 million in funding to develop an implant-based treatment system for cancer that aims to improve the outcomes of immunotherapy treatments. The system, called HAMMR, continuously monitors the patient's cancer and adjusts the immunotherapy dose in real-time. The implant delivers immunotherapy drugs to the patient in a closed-loop system and communicates wirelessly with charging devices. If successful, the implant holds promise for treating a broad range of peritoneal cancers affecting different organs. The first clinical trial focusing on recurrent ovarian cancer is currently underway."

**Annotated spans:** ['The first clinical trial focusing on recurrent ovarian cancer is currently underway.']
