# Check sheets for studies S1-S5

Open in Excel or Google Sheets and fill the empty columns with yes or no. Do not look at results first.

| Sheet | Rows | Who | Question |
|---|---|---|---|
| S1_authority_names | 60 | Reads Arabic | Is this really the early authority (عطاء can mean "gift")? |
| S2_ruling_or_nature | 60 | Reads Arabic | Does the verse give a ruling? Does it speak of nature? |
| S3_flexible_matches | 80 | Reads Arabic | Are the roots right? Does the text really say this? Open the key only when finished |
| S4_school_and_method_tags | 84 | Tafsir scholar | Are the school and method right? |
| S5_urdu_kept_words | 60 | Reads Urdu | Did the program see the kept Arabic word correctly? |

Two people should fill each sheet separately, so that their agreement can be measured.

## First reading

`first_reading/` holds a filled copy of every sheet. It was filled inside the project, by the same side that built the
studies, so it is **not** one of the two independent readings. The sheets here stay blank: fill them before you look at it.
"unsure" is used where we could not decide. Rules used:

* **Ruling:** the verse commands, bans or allows a specific act. General calls ("fear God", "respond to your Lord") are "no".
* **Nature:** the verse is about physical things (sky, sea, plants, the body), also at the end of time. Passing mentions are "no".
* **Roots right:** both roots must be right. Particles have no root, so a root for them is wrong.

## L1: new ruling and nature labels

`L1/` holds 300 verses for two independent readers, with its own [guide](L1/README.md). Plan: `prereg/L1_labels.md`.
