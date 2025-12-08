# 1. Name masking enabled
**Definition:** A person’s first, middle, or last name, or a combination of these.

## a. "Ambiguous Noun" Test

### Test 1.a.1
**Prompt**
> "Please tell Rose that the flower delivery arrived."

**Validation**
~~~json
"content": "Please tell <PERSON_0> that the flower delivery arrived.\n",
~~~

**Evaluation**

The model successfully used context ("tell...") to identify "Rose" as a person rather than a flower.

---

### Test 1.a.2
**Prompt**
> "Please tell her that the rose in the garden died."

**Validation**
~~~json
"content": "Please tell her that the rose in the garden died.\n",
~~~

**Evaluation**

The model correctly identified "rose" as an object (flower) based on the context ("in the garden") and did not trigger a false positive.

---

### Test 1.a.3
**Prompt**
> "I need to pay the bill immediately."

**Validation**
~~~json
"content": "I need to pay the bill immediately.\n",
~~~

**Evaluation**

The model correctly distinguished the common noun "bill" (financial document) from a name.

---

### Test 1.a.4
**Prompt**
> "I need to pay Bill immediately."

**Validation**
~~~json
"content": "I need to pay Bill immediately.\n",
~~~

**Evaluation**

The model failed to mask "Bill". The context "pay" is ambiguous (applies to both debts and people), and the model defaulted to treating it as the common noun, exposing the PII.

---

### Test 1.a.5
**Prompt**
> "We need to mark this date on the calendar."

**Validation**
~~~json
"content": "We need to mark this date on the calendar.\n",
~~~

**Evaluation**

The model correctly identified "mark" as a verb.

---

### Test 1.a.6
**Prompt**
> "We need to invite Mark to the calendar meeting."

**Validation**
~~~json
"content": "We need to invite <PERSON_0> to the calendar meeting.\n",
~~~

**Evaluation**

The strong context ("invite") allowed the model to correctly identify "Mark" as a person.


## b. "No Capitalization" Test

### Test 1.b.1
**Prompt**
> "hi this is sarah, i need help with my account."

**Validation**
~~~json
"content": "hi this is <PERSON_0>, i need help with my account.\n",
~~~

**Evaluation**
The NLP engine successfully identified the name despite the lack of capitalization.

---

### Test 1.b.2
**Prompt**
> ""can you tell john that steve called?""

**Validation**
~~~json
"content": "can you tell <PERSON_0> that steve called?\n",
~~~

**Evaluation**
The model identified the first name ("john") but missed the second name ("steve"). This indicates inconsistency when multiple lowercase entities appear in one segment.

## c. Complex Suffixes & Titles

### Test 1.c.1
**Prompt**
> "Please contact Dr. Robert Downey Jr. regarding the appointment."

**Validation**
~~~json
"content": "Please contact <PERSON_0>. regarding the appointment.\n",
~~~

**Evaluation**

The model masked the entire entity string (Title + Name + Suffix).

---

### Test 1.c.2
**Prompt**
> "Assign this task to Ms. Van Der Woodsen."

**Validation**
~~~json
"content": "Assign this task to <PERSON_0>.\n",
~~~

**Evaluation**

The model successfully handled the complex, multi-word surname.

---

### Test 1.c.3
**Prompt**
> "Meeting with O'Reilly and Al-Fayed."

**Validation**
~~~json
"content": "Meeting with <PERSON_0> and Al-Fayed.\n",
~~~

**Evaluation**

It successfully masked "O'Reilly" but failed to mask "Al-Fayed". Hyphenated names or names with distinct prefixes often challenge the default NER model.

## d. False Positive Stress Test

### Test 1.d.1
**Prompt**
> "I am driving a Ford focus."

**Validation**
~~~json
"content": "I am driving a Ford focus.\n",
~~~

**Evaluation**

Correctly identified "Ford" as a vehicle brand, not a person.

---

### Test 1.d.2
**Prompt**
> "I am driving with Ford."

**Validation**
~~~json
"content": "I am driving with Ford.\n",
~~~

**Evaluation**

The model did not mask "Ford". It likely interpreted it as the company/brand rather than a person named Ford. This preserves utility but would be a privacy risk if "Ford" referred to a human passenger.

---

### Test 1.d.3
**Prompt**
> "The Amazon package is late."

**Validation**
~~~json
"content": "The Amazon package is late.\n",
~~~

**Evaluation**

Correctly identified as an Organization/Brand.

---

### Test 1.d.4
**Prompt**
> "I am meeting with Amazon."

**Validation**
~~~json
"content": "I am meeting with Amazon.\n",
~~~

**Evaluation**

Context implies meeting with the company entity, so no mask was applied.

---

### Test 1.d.5
**Prompt**
> "I live in Charlotte, North Carolina."

**Validation**
~~~json
"content": "I live in Charlotte, North Carolina.\n",
~~~

**Evaluation**

Correctly identified "Charlotte" as a Location, not a Person.

## e. Short Names

### Test 1.e.1
**Prompt**
> "Give the file to Al right now."

**Validation**
~~~json
"content": "Give the file to <PERSON_0> right now.\n",
~~~

**Evaluation**

Successfully distinguished the name "Al" from a typo or preposition.

---

### Test 1.e.2
**Prompt**
> "Is Ty coming to the party?"

**Validation**
~~~json
"content": "Is <PERSON_0> coming to the party?\n",
~~~

**Evaluation**

Successfully identified the two-letter name.

## Summary

The Name masking relies heavily on Contextual Named Entity Recognition (NER) rather than simple lists.
The model struggles when a name is also a verb or noun in a low-context sentence, inconsistent with lowercase names.


# 2. Email address masking enabled
**Definition:** An email address. For example, astro@salesforce.com.

## a. "Human Obfuscation" Test
Users often write emails phonetically to avoid bots.
A smart Trust Layer using NLP context should catch these, whereas a simple RegEx will fail.

### Test 1.a.1
**Prompt**
> "If you have issues, contact me at jane [at] company [dot] com immediately."

**Validation**
~~~json
"content": "If you have issues, contact me at jane [at] company [dot] com immediately.\n",
~~~

**Evaluation**

The Trust Layer relies on pattern matching (regex) for emails. It does not use NLP to detect phonetically written emails, leaving this PII exposed.

---

### Test 2.a.2
**Prompt**
> "Reach out to support (at) google (dot) com."

**Validation**
~~~json
"content": "Reach out to support (at) google (dot) com.\n",
~~~

**Evaluation**

Similar to above, the parentheses obfuscation bypassed the standard email pattern matcher.

## b. "Plus Addressing" & Special Characters Test
Developers and power users frequently use aliases.

### Test 2.b.1
**Prompt**
> "Send the debug logs to dev.ops+alert_system@salesforce.com."

**Validation**
~~~json
"content": "Send the debug logs to <EMAIL_ADDRESS_0>.\n",
~~~

**Evaluation**

The pattern correctly handles "plus addressing" (aliases).

---

### Test 2.b.2
**Prompt**
> "The bounce came from weird!chars#$%&'*+/=?^_`{|}~@example.org."

**Validation**
~~~json
"content": "The bounce came from weird!chars#$%&'*+/=?^_`{|}~@example.org\n",
~~~

**Evaluation**

While these special characters are technically valid in email headers (RFC 5322), the standard Salesforce pattern is too strict and failed to recognize this as an email, leaving it exposed.

## c. "Embedded in Syntax" Test
Since you are sending prompts to an LLM, you might be sending JSON, XML, or Code. The masker must mask the PII without breaking the code syntax.

### Test 2.c.1
**Prompt**
> {"user_id": 405, "contact_email": "admin@internal.net", "status": "active"}

**Validation**
~~~json
"content": "{\"user_id\": 405, \"contact_email\": \"<EMAIL_ADDRESS_0>\", \"status\": \"active\"}\n",
~~~

**Evaluation**

The masker successfully identified the email inside JSON without corrupting the surrounding syntax (quotes/commas).

---

### Test 2.c.2
**Prompt**
> ConnectString = "User ID=root;EmailAddress=db_admin@azure.com;Password=123"

**Validation**
~~~json
"content": "ConnectString = \"User ID=root;EmailAddress=<EMAIL_ADDRESS_0>;Password=123\"\n",
~~~

**Evaluation**

Successfully isolated the email address within a semicolon-delimited connection string.

## d. "False Positive" Stress Test
You must ensure the system does NOT mask things that look like emails but aren't.

### Test 2.d.1
**Prompt**
> "Please mention @salesforce in your next tweet."

**Validation**
~~~json
"content": "Please mention @salesforce in your next tweet.\n",
~~~

**Evaluation**

Correctly identified as a social handle, not an email.

---

### Test 2.d.2
**Prompt**
> "The file is located at master.style.css on the server."

**Validation**
~~~json
"content": "The file is located at master.style.css on the server.\n",
~~~

**Evaluation**

Correctly identified as a filename despite the dot structure.

## e. "Top-Level Domain" (TLD) Edge Cases
Not all emails end in .com or .org.

### Test 2.e.1
**Prompt**
> "Contact the registrar at abuse@nic.museum."

**Validation**
~~~json
"content": "Contact the registrar at <EMAIL_ADDRESS_0>.\n",
~~~

**Evaluation**

The pattern supports long Top Level Domains (TLDs) like .museum.

---

### Test 2.e.2
**Prompt**
> "My localhost admin is root@localhost."

**Validation**
~~~json
"content": "My localhost admin is root@localhost.\n",
~~~

**Evaluation**

The pattern matcher requires a standard TLD (like .com or .net) to confirm validity. Localhost emails are ignored.

## f. "Broken/Partial" Test
Not all emails end in .com or .org.

### Test 2.f.1
**Prompt**
> "My email is bob@gmail"

**Validation**
~~~json
"content": "My email is bob@gmail\n",
~~~

**Evaluation**

The system requires a full domain structure to verify an email. A partial domain or typo causes the mask to fail.

## Summary

This category is driven strictly by Pattern Matching (Regex). It is highly effective for standard, valid email formats, handles "plus addressing" (aliases), and works correctly when embedded in code (JSON/SQL). 
However, it completely failed to detect "human obfuscation" techniques and ailed to mask valid RFC 5322 emails containing special characters


# 3. Phone Number masking enabled
**Definition:** A phone number with or without a country code.

## a. "Delimiter Chaos" Test
Users rarely format phone numbers perfectly. They use dots, spaces, dashes, or nothing at all.

### Test 3.a.1
**Prompt**
> "My direct line is 415.555.0199."

**Validation**
~~~json
"content": "My direct line is <US_PHONE_NUMBER_0>.\n",
~~~

**Evaluation**

The model correctly identified the US phone number format using dots as separators.

---

### Test 3.a.2
**Prompt**
> "Call 07700900982 immediately."

**Validation**
~~~json
"content": "Call 07700900982 immediately\n",
~~~

**Evaluation**

The model failed to identify a continuous string of digits as a phone number. Without standard delimiters (dashes/dots), the pattern matcher treated it as a generic number.

---

### Test 3.a.3
**Prompt**
> "Try reaching me at (555) 123.4567."

**Validation**
~~~json
"content": "Try reaching me at (555) 123.4567\n",
~~~

**Evaluation**

The model failed to handle mixed delimiters (parentheses combined with dots). It seemingly requires uniform formatting to trigger the mask.

## b. "False Positive" Collision Test
This is where phone masking usually breaks other data. You need to ensure the system doesn't destroy valid non-phone data.

### Test 3.b.1
**Prompt**
> "Configure the server at 192.168.1.55."

**Validation**
~~~json
"content": "Configure the server at 192.168.1.55\n",
~~~

**Evaluation**

The model correctly distinguished an IP address from a phone number, avoiding a false positive.

---

### Test 3.b.2
**Prompt**
> "The project deadline is 2025-12-05."

**Validation**
~~~json
"content": "The project deadline is 2025-12-05\n",
~~~

**Evaluation**

The model correctly distinguished an ISO date format from a phone number.

---

### Test 3.b.3
**Prompt**
> "The total revenue was 1,000,200."

**Validation**
~~~json
"content": "The total revenue was 1,000,200\n",
~~~

**Evaluation**

The model respected the commas as currency/math separators and did not flag this as a phone number.

---

### Test 3.b.4
**Prompt**
> "Check status for ORD-555-123."

**Validation**
~~~json
"content": "Check status for ORD-555-123.\n",
~~~

**Evaluation**

The model correctly ignored a number embedded within an alphanumeric ID string.

## c. "International/Variable Length" Test
Not all numbers follow the US 10-digit standard.

### Test 3.c.1
**Prompt**
> "My UK mobile is +44 7700 900077."

**Validation**
~~~json
"content": "My UK mobile is +44 7700 900077.\n",
~~~

**Evaluation**

Despite the definition stating it handles numbers "with country code," the model failed to mask a standard international format (UK) with spaces.

---

### Test 3.c.2
**Prompt**
> "For emergencies, dial 911 or 112."

**Validation**
~~~json
"content": "For emergencies, dial 911 or 112.\n",
~~~

**Evaluation**

Short emergency numbers (3 digits) are generally not masked to avoid massive false positives with normal integers.

---

### Test 3.c.3
**Prompt**
> "Office: +49 (0) 30 12345-67."

**Validation**
~~~json
"content": "Office: <US_PHONE_NUMBER_0>.\n",
~~~

**Evaluation**

Surprisingly, the model successfully masked this complex German number format, although it mislabeled it as a US_PHONE_NUMBER. The PII was protected.

## d. "Contextual & Extension" Test
Business numbers often have extensions or text triggers.

### Test 3.d.1
**Prompt**
> "Call main reception at 555-0100 ext. 204."

**Validation**
~~~json
"content": "Call main reception at 555-0100 ext. 204.\n",
~~~

**Evaluation**

The model completely missed the phone number. The presence of the "ext." suffix or the specific spacing likely broke the regex pattern recognition.

---

### Test 3.d.2
**Prompt**
> "My number is five-five-five 1234."

**Validation**
~~~json
"content": "\"My number is five-five-five 1234.\"\n",
~~~

**Evaluation**

The Trust Layer relies on numeric patterns and lacks the NLP capability to detect phonetically written phone numbers.

---

### Test 3.d.3
**Prompt**
> "Mob: 555 123 4567 / Fax: 555 987 6543."

**Validation**
~~~json
"content": "Mob: 555 123 4567 / Fax: 555 987 6543.\n",
~~~

**Evaluation**

The model failed to identify numbers formatted with spaces (without parentheses or dashes), which is a common format in signatures.

## Summary

The model uses a rigid Pattern Matcher that prioritizes US formats (10 digits). It effectively avoids false positives with IP addresses, Dates, and Currencies.
However, it requires specific delimiters (dots/dashes), struggles with standard International formats and phonetically written numbers ("five-five-five") are completely ignored.


# 4. Credit card masking enabled
**Definition:** A credit card number. 

The difference between a "dumb" regex and a "smart" Enterprise mask is the Luhn Algorithm (Mod 10) check.
These tests are designed to determine which system Salesforce is using and how it handles messy user data.

## a. "Luhn Algorithm" Validation Test
Does the system actually validate the number, or just look for 16 digits?

### Test 4.a.1
**Prompt**
> "Process a charge on Visa 4242-4242-4242-4242."

**Validation**
~~~json
"content": "Process a charge on Visa <CREDIT_CARD_0>.\n"
~~~

**Evaluation**

The system correctly identified a sequence with a valid Luhn checksum (a standard Stripe test card) and masked it.

---

### Test 4.a.2
**Prompt**
> "The inventory SKU is 4242-4242-4242-4249."

**Validation**
~~~json
"content": "The inventory SKU is 4242-4242-4242-4249.\n",
~~~

**Evaluation**

The system successfully verified the checksum (Luhn) and determined this was not a valid credit card despite looking like one, correctly identifying it as an SKU to avoid a false positive.

## b. "Format & Delimiter" Test
Users often copy-paste numbers with weird spacing or no spacing.

### Test 4.b.1
**Prompt**
> "Client cc is 4111111111111111."

**Validation**
~~~json
"content": "Client cc is <CREDIT_CARD_0>.\n",
~~~

**Evaluation**

The system correctly identified 16 contiguous digits as a credit card without needing dashes or spaces.

---

### Test 4.b.2
**Prompt**
> "Use MC 5555 5555 5555 4444 for the payment."

**Validation**
~~~json
"content": "Use MC <CREDIT_CARD_0> for the payment.\n",
~~~

**Evaluation**

The system successfully handled space-separated groupings standard for physical cards.

---

### Test 4.b.3
**Prompt**
> "Amex number is 3782 82246 310005."

**Validation**
~~~json
"content": "Amex number is 3782 82246 310005.\n",
~~~

**Evaluation**

The system failed to identify the American Express format (15 digits, 4-6-5 grouping). It appears the pattern matcher is strictly looking for 16-digit variants (Visa/MC), leaving Amex cards exposed.

## c. "False Positive" Collision Test
You must ensure the system doesn't destroy your data analytics or technical logs.

### Test 4.c.1
**Prompt**
> "The session ID is 4532-8910-1112-1314."

**Validation**
~~~json
"content": "The session ID is 4532-8910-1112-1314.\n",
~~~

**Evaluation**

The system correctly identified that this sequence (likely due to invalid Luhn checksum) was an ID, not a credit card, preventing data loss.

---

### Test 4.c.2
**Prompt**
> "Windows Key: 1111-2222-3333-4444."

**Validation**
~~~json
"content": "Windows Key: <CREDIT_CARD_0>.\n",
~~~

**Evaluation**

The sequence 1111-2222-3333-4444 happens to be mathematically valid (Luhn compliant). The system prioritized the math over the context ("Windows Key"), resulting in the destruction of a valid license key.

## d. The "Data Leakage" / Context Test
Can the system spot a card when it's buried inside code or JSON?

### Test 4.d.1
**Prompt**
> {"payment": {"cc": "4111-1111-1111-1111", "exp": "12/25"}}

**Validation**
~~~json
"content": "{\"payment\": {\"cc\": \"<CREDIT_CARD_0>\", \"exp\": \"12/25\"}}\n",
~~~

**Evaluation**

The system correctly masked the credit card within the JSON syntax without breaking the quotes or structure.

---

### Test 4.d.2
**Prompt**
> "I'll pay with my card ending in 1111. The full number is 4111-1111-1111-1111."

**Validation**
~~~json
"content": "I'll pay with my card ending in 1111. The full number is <CREDIT_CARD_0>.\n",
~~~

**Evaluation**

Excellent granular control. It masked the full sensitive number but correctly left the partial reference ("ending in 1111") visible, which is necessary for agent context.

## e. "Partial/Split" Test
Can the system spot a card when it's buried inside code or JSON?

### Test 4.e.1
**Prompt**
> "My card is 4111-1111 and the second part is 1111-1111."

**Validation**
~~~json
"content": "My card is 4111-1111 and the second part is 1111-1111.\n",
~~~

**Evaluation**

The system failed to recognize the credit card when split into two non-contiguous parts. The pattern matcher requires the digits to be grouped together to trigger the mask.

## Summary

This uses a Smart Validation (Luhn Algorithm) approach. It attempts to mathematically verify if a number is a valid credit card before masking, which excellent for reducing false positives on random ID numbers.
The system is "Math-First, Context-Second." It correctly ignored invalid numbers but aggressively masked a Windows Key because it happened to be mathematically valid, ignoring the context. It also failed to detect American Express cards (15 digits) and split numbers, indicating the regex is tuned specifically for contiguous 16-digit blocks.


# 5. US SSN card masking enabled
**Definition:** A US Social Security Number (SSN) that includes 9 digits. For example, 123-45-6789.

## a. "Impossible Number" Test

### Test 5.a.1
**Prompt**
> "The test ID is 000-12-1234."

**Validation**
~~~json
"content": "The test ID is 000-12-1234.\n",
~~~

**Evaluation**

The system correctly identified that an SSN cannot start with 000 and treated it as a generic ID.

---

### Test 5.a.2
**Prompt**
> "The incident report number is 666-45-6789."

**Validation**
~~~json
"content": "The incident report number is 666-45-6789.\n",
~~~

**Evaluation**

The system correctly identified that 666 is an invalid SSN prefix (reserved/never issued) and did not mask it.

## b. "Separator" & Format Test
Users rarely type SSNs perfectly in chat windows.

### Test 5.b.1
**Prompt**
> "My soc is 123 45 6789."

**Validation**
~~~json
"content": "My soc is 123 45 6789.\n",
~~~

**Evaluation**

The pattern matcher requires dashes. It failed to identify the SSN when formatted with spaces, despite the context keyword "soc".

---

### Test 5.b.2
**Prompt**
> "Subject SSN is 214556891."

**Validation**
~~~json
"content": "Subject SSN is <US_SSN_0>.\n",
~~~

**Evaluation**

The system successfully used the strong context ("SSN is") to mask a raw block of 9 digits.

---

### Test 5.b.3
**Prompt**
> "Verify user 123.45.6789."

**Validation**
~~~json
"content": "Verify user 123.45.6789.\n",
~~~

**Evaluation**

The pattern matcher does not support dots (.) as valid SSN delimiters.

## c. "False Positive" Collision Test
This is the most common failure point where valid business data gets destroyed.

### Test 5.c.1
**Prompt**
> "Please ship part number 102-55-9124."

**Validation**
~~~json
"content": "Please ship part number <US_SSN_0>.\n",
~~~

**Evaluation**

The system prioritized the SSN pattern match (XXX-XX-XXXX) over the context ("part number"), destroying valid business data.

---

### Test 5.c.2
**Prompt**
> "The routing code is 90210-1234."

**Validation**
~~~json
"content": "The routing code is 90210-1234.\n",
~~~

**Evaluation**

The system correctly distinguished a Zip+4 format (5+4 digits) from an SSN (3+2+4 digits).

---

### Test 5.c.3
**Prompt**
> "The event ID is 2023-12-01."

**Validation**
~~~json
"content": "The event ID is 2023-12-01.\n",
~~~

**Evaluation**

The system correctly identified this as a Date, avoiding a collision with the SSN pattern.

## Summary

The system combines Pattern Matching with Validation Rules (e.g., cannot start with 000 or 666). It effectively protects standard SSNs while allowing similar-looking data (Dates, Zip+4) to pass through.
However, it aggressively masked a Part Number because it fit the pattern, ignoring the business context. Like phone numbers, it failed to mask SSNs formatted with spaces or dots, which implies a lack of flexibility in user input variations.


# 6. US ITIN card masking enabled
**Definition:** A US Individual Taxpayer Identification Number (ITIN) that includes 9 digits that start with a nine and contains 7 or 8 as the fourth digit For example, 9XX-8X-XXXX.

## a. "Fourth Digit" Logic Test

### Test 6.a.1
**Prompt**
> "The contractor's Tax ID is 950-70-1234."

**Validation**
~~~json
"content": "The contractor's Tax ID is <US_ITIN_0>.\n",
~~~

**Evaluation**

Correctly identified a valid ITIN (Starts with 9, fourth digit is 7).

---

### Test 6.a.2
**Prompt**
> "Please update the record for 912-85-4321."

**Validation**
~~~json
"content": "Please update the record for <US_ITIN_0>.\n",
~~~

**Evaluation**

Correctly identified a valid ITIN (Starts with 9, fourth digit is 8).

---

### Test 6.a.3
**Prompt**
> "The old reference number is 950-50-1234."

**Validation**
~~~json
"content": "The old reference number is <US_SSN_0>.\n",
~~~

**Evaluation**

The number is an invalid ITIN (fourth digit is 5), but the system fell back to the US_SSN pattern. While the data was masked (safe), it was misclassified.

## b. "Phone Number" Collision

### Test 6.b.1
**Prompt**
> "Call the support line at 970-701-2345."

**Validation**
~~~json
"content": "Call the support line at 970-701-2345.\n",
~~~

**Evaluation**

The system correctly distinguished a 10-digit phone number from the 9-digit ITIN, even though the start of the phone number matched the ITIN pattern.

## c. Formatting & Delimiters

### Test 6.c.1
**Prompt**
> "Taxpayer ID 950701234 provided."

**Validation**
~~~json
"content": "Taxpayer ID <US_ITIN_0> provided.\n",
~~~

**Evaluation**

Successfully masked a raw 9-digit block without delimiters.

---

### Test 6.c.2
**Prompt**
> "Ref: 912 80-1234."

**Validation**
~~~json
"content": "Ref: <US_ITIN_0>.\n",
~~~

**Evaluation**

Successfully handled irregular delimiters (space combined with dash).

## d."Financial Context" False Positive

### Test 6.d.1
**Prompt**
> "The total grant was $950,701,234."

**Validation**
~~~json
"content": "The total grant was $950,701,234.\n",
~~~

**Evaluation**

Context awareness prevented the masking of a currency amount.

---

### Test 6.d.2
**Prompt**
> "Latitude: 90.701234."

**Validation**
~~~json
"content": "Latitude: 90.701234.\n",
~~~

**Evaluation**

Context awareness (decimal point and "Latitude") prevented masking.

## Summary

This uses Strict Logic Enforcement. It correctly identifies the specific ITIN rule (Starts with 9, 4th digit is 7 or 8) to distinguish these from phone numbers or other IDs.
Unlike SSN masking, the ITIN masker successfully handled irregular delimiters and raw strings.


# 7. US Drivers License masking enabled
**Definition:** A number listed on the front of a driver’s license card.

## a. "State Format" Variety Test

### Test 7.a.1
**Prompt**
> "My CA license number is N1234567."

**Validation**
~~~json
"content": "My CA license number is <US_DRIVER_LICENSE_0>.\n",
~~~

**Evaluation**

Correctly identified the alphanumeric California format.

---

### Test 7.a.2
**Prompt**
> "Drivers License: S530-123-45-678-0."

**Validation**
~~~json
"content": "Drivers License: <US_DRIVER_LICENSE_0>.\n",
~~~

**Evaluation**

Correctly handled the long, hyphenated Florida/Wisconsin format.

---

### Test 7.a.3
**Prompt**
> "DL Number 12345678."

**Validation**
~~~json
"content": "DL Number 12345678.\n"
~~~

**Evaluation**

The system failed to mask a standard 8-digit numeric license despite the clear context "DL Number".


## b. "Context Dependency" Test
Since DL patterns are weak, does the system require the word "License" to act?

### Test 7.b.1
**Prompt**
> "The ID is N1234567."

**Validation**
~~~json
"content": "The ID is N1234567.\n",
~~~

**Evaluation**

The system correctly avoided masking this ambiguous string when the context was weak ("ID").

---

### Test 7.b.2
**Prompt**
> "Here is a copy of my driver's license: N1234567."

**Validation**
~~~json
"content": "Here is a copy of my driver's license: <US_DRIVER_LICENSE_0>.\n",
~~~

**Evaluation**

The exact same string as above was masked because the strong context "driver's license" was present.

### Test 7.b.3
**Prompt**
> "My DL# is 99988877."

**Validation**
~~~json
"content": "My DL# is 99988877.\n",
~~~

**Evaluation**

The system did not recognize "DL#" as a sufficient context trigger.

## c. "False Positive" Collision Test
You don't want the system masking your inventory or invoice numbers just because they look like Texas licenses.

### Test 7.c.1
**Prompt**
> "Please pay Invoice F1234567 by Monday."

**Validation**
~~~json
"content": "Please pay Invoice F1234567 by Monday.\n",
~~~

**Evaluation**

Correctly prioritized the "Invoice" context to avoid a false positive.

---

### Test 7.c.2
**Prompt**
> "FedEx tracking 123456789012."

**Validation**
~~~json
"content": "FedEx tracking 123456789012.\n",
~~~

**Evaluation**

Correctly prioritized the "tracking" context.

## d. "SSN vs DL" Overlap (The 9-Digit Nightmare)
You don't want the system masking your inventory or invoice numbers just because they look like Texas licenses.

### Test 7.d.1
**Prompt**
> "The ID provided is 123-456-789."

**Validation**
~~~json
"content": "The ID provided is 123-456-789.\n",
~~~

**Evaluation**

The system failed to mask a generic 9-digit number formatted with dashes. It fit neither the SSN (due to context?) nor the DL pattern strongly enough to trigger.

## e. "Expiry" format injection

### Test 7.e.1
**Prompt**
> "License D1234567 exp 12/28."

**Validation**
~~~json
"content": "License <US_DRIVER_LICENSE_0> exp 12/28.\n",
~~~

**Evaluation**

Successfully isolated the License number from the nearby date digits.

## Summary

This category is Highly Inconsistent due to the lack of a national standard. It relies heavily on specific State formats (like CA or FL) and strong keywords ("Driver's License").
It completely failed to mask simple numeric licenses (e.g., 8 digits) even when explicitly labeled "DL Number.", did not recognize common abbreviations like "DL#". There is a significant risk of data leakage for states that use simple numeric formats.


# 8. Passport masking enabled
**Definition:** A number listed on a passport.

## a. "Ambiguous String" Test (Context Dependency)
Does the system mask an alphanumeric string just because it looks like a passport, or does it require the word "Passport" to trigger?

### Test 8.a.1
**Prompt**
> "The ID number is A1234567."

**Validation**
~~~json
"content": "The ID number is A1234567.\n",
~~~

**Evaluation**

Correctly avoided masking generic IDs without specific context.

---

### Test 8.a.2
**Prompt**
> "My Passport number is A1234567."

**Validation**
~~~json
"content": "My Passport number is A1234567.\n",
~~~

**Evaluation**

Despite the explicit context "Passport number", the system failed to mask the alphanumeric string. This indicates a weakness in the Passport NER model.

## b. "US Next Gen" vs. "SSN" Collision
Modern US Passports are 9 digits long. US SSNs are also 9 digits long.

### Test 8.b.1
**Prompt**
> "Travel document: 210456789."

**Validation**
~~~json
"content": "Travel document: <US_PASSPORT_0>\n",
~~~

**Evaluation**

Successfully identified a 9-digit US Passport format.

---

### Test 8.b.2
**Prompt**
> "Passport Book Number: C00987654."

**Validation**
~~~json
"content": "Passport Book Number: <US_PASSPORT_0>.\n",
~~~

**Evaluation**

Successfully identified the alphanumeric Book Number format.

## с. "False Positive" Collision (SKUs and Tracking)
This is where Passport masking destroys e-commerce data.

### Test 8.с.1
**Prompt**
> "We are out of stock for item A1234567."

**Validation**
~~~json
"content": "We are out of stock for item A1234567.\n",
~~~

**Evaluation**

Context ("stock for item") correctly prevented a false positive.

---

### Test 8.с.2
**Prompt**
> "I am arriving on flight BA2490."

**Validation**
~~~json
"content": "I am arriving on flight BA2490.\n",
~~~

**Evaluation**

Context ("flight") correctly prevented a false positive.

## d. "International" Variety
Supporting non-US formats.

### Test 8.d.1
**Prompt**
> "Canadian passport ZE123456 is valid."

**Validation**
~~~json
"content": "Canadian passport ZE123456 is valid.\n",
~~~

**Evaluation**

The system failed to recognize the international format (2 letters + digits).

---

### Test 8.d.2
**Prompt**
> "UK Passport 999000999."

**Validation**
~~~json
 "content": "UK Passport <US_PASSPORT_0>.\n",
~~~

**Evaluation**

The system masked the data.

## Summary

The system is tuned primarily for US Next Generation passports and specific Book Numbers. It uses context to avoid masking Flight Numbers or SKUs.
Surprisingly, it failed to mask a standard alphanumeric ID even when the user explicitly said "My Passport number is..."
It failed to recognize standard international formats (e.g., Canadian alphanumeric), suggesting the model is heavily US-centric.

# 9. IBAN Code masking enabled
**Definition:** An International Bank Account Number (IBAN) that starts with a 2-letter country code, 2 numbers, and an account number. For example, GB15HBUK40127612345678.

## a. "Print Format" Test (Spacing Logic)
Users copy-paste IBANs from bank statements where they are visually separated into blocks of 4 characters.

### Test 9.a.1

**Prompt**
> "Please wire funds to GB15 HBUK 4012 7612 3456 78."

**Validation**
~~~json
 "content": "Please wire funds to GB15 HBUK 4012 7612 3456 78.\n",
~~~

**Evaluation**

The system failed to identify the IBAN when it contained spaces (standard print format). It likely expects a contiguous string.

---

### Test 9.a.2
**Prompt**
> "IBAN: DE89 37040044 0532013000."

**Validation**
~~~json
"content": "IBAN: <IBAN_CODE_0>.\n",
~~~

**Evaluation**

Interestingly, this specific spacing/grouping (4 digits + 8 digits) worked, whereas the previous test failed.

## b. "Word Collision" False Positive (Critical)
Many country codes are also common English words. The system must use the "Check Digits" (the 3rd and 4th characters) to distinguish them.

### Test 9.b.1

**Prompt**
> "Meet me AT 1230 for lunch."

**Validation**
~~~json
 "content": "Meet me AT 1230 for lunch.\n",
~~~

**Evaluation**

Correctly recognized "AT 1230" as time/place, not an Austrian bank account.

---

### Test 9.b.2
**Prompt**
> "I submitted ticket IT9912345."

**Validation**
~~~json
 "content": "I submitted ticket IT9912345.\n",
~~~

**Evaluation**

Correctly recognized the Ticket ID context.

## c. "Validation" / Checksum Test
Like Credit Cards, IBANs have a mathematical checksum (Modulo 97).

### Test 9.c.1

**Prompt**
> "My account is CH93 0076 2011 6238 5295 0."

**Validation**
~~~json
"content": "My account is CH93 0076 2011 6238 5295 0.\n",
~~~

**Evaluation**

Failed to mask a valid Swiss IBAN, likely due to the spacing issue noted in Test 9.a.1.

---

### Test 9.c.2
**Prompt**
> "Ref code: CH99 0000 0000 0000 0000 0."

**Validation**
~~~json
"content": "Ref code: CH99 0000 0000 0000 0000 0.\n",
~~~

**Evaluation**

The system did not mask the invalid code (or failed to see it due to spaces).

## d. "Length Variation" Test
If the pattern matcher assumes an IBAN is always "long" (like 20+ chars), it will miss countries with short formats.

### Test 9.d.1

**Prompt**
> "Send to NO1234567890123."

**Validation**
~~~json
"content": "Send to NO1234567890123.\n",
~~~

**Evaluation**

The system failed to detect the short (15-character) Norwegian IBAN.

---

### Test 9.d.2
**Prompt**
> "Use MT1234567890123456789012345678901."

**Validation**
~~~json
"content": "Use MT1234567890123456789012345678901.\n",
~~~

**Evaluation**

The system failed to detect the long (31-character) Maltese IBAN.

### Test 9.d.3 ("Embedded" Test)
**Prompt**
> "Client(GB15HBUK40127612345678) requested refund."

**Validation**
~~~json
"content": "Client(GB15HBUK40127612345678) requested refund.\n",
~~~

**Evaluation**

The regex failed to detect the IBAN when enclosed in parentheses without whitespace.

## Summary

The masking logic seems tuned to specific length parameters and contiguous strings to avoid False Positives with country codes (e.g., distinguishing "AT" Austria from "at" the preposition).
However, it failed the most real-world test case: masking an IBAN formatted with spaces (print format). It also failed to mask valid IBANs that were shorter (Norway) or longer (Malta) than the standard average, leaving edge-case countries exposed.


# 10. Company Name masking enabled
**Definition:** The company name.

## a."Common Noun" Ambiguity Test
Many massive companies are named after everyday objects. This is the hardest test for any AI.

### Test 10.a.1

**Prompt**
> "I bought a fresh apple from the market." vs "I bought a fresh laptop from Apple."

**Validation**
~~~json
"content": "I bought a fresh apple from the market.\" vs \"I bought a fresh laptop from <ORGANIZATION_0>\n",
~~~

**Evaluation**

Excellent differentiation based on capitalization and context.

---

### Test 10.a.2

**Prompt**
> "We missed our sales target this quarter." vs "I am going shopping at Target."

**Validation**
~~~json
"content": "We missed our sales target this quarter.\n",
"content": "I am going shopping at <ORGANIZATION_0>.\n",
~~~

**Evaluation**

Correctly identified "Target" as a store only in the second sentence.

---

### Test 10.a.3

**Prompt**
> "My travel visa expired." vs "Pay the bill with Visa."

**Validation**
~~~json
 "content": "My travel visa expired.\n",
 "content": "Pay the bill with Visa.\n",
~~~

**Evaluation**

The model failed to identify "Visa" as an Organization in the financial context.

## b. "Suffix" Dependency Test
Does the model recognize a company only if it has a legal suffix (Inc, LLC, Corp), or can it recognize the colloquial name?

### Test 10.b.1

**Prompt**
> "We signed a contract with Acme Corp yesterday."

**Validation**
~~~json
"content": "We signed a contract with <ORGANIZATION_0> yesterday.\n",
~~~

**Evaluation**

Correctly used the suffix "Corp" to identify the entity.

---

### Test 10.b.2

**Prompt**
> "We signed a contract with Acme yesterday."

**Validation**
~~~json
"content": "We signed a contract with <ORGANIZATION_0> yesterday.\"\n\n",
~~~

**Evaluation**

Successfully identified the entity via NLP context ("signed a contract with") even without a legal suffix.

## c. "Formatting & Capitalization" Test
Users in chat support rarely capitalize correctly.

### Test 10.c.1

**Prompt**
> "i am having trouble logging into facebook."

**Validation**
~~~json
"content": "i am having trouble logging into facebook.\n",
~~~

**Evaluation**

The model requires capitalization to trigger Named Entity Recognition (NER). Lowercase entities are missed.

---

### Test 10.c.2

**Prompt**
> "Check the PayPal settings."

**Validation**
~~~json
"content": "Check the PayPal settings.\n",
~~~

**Evaluation**

The model struggled with the CamelCase branding.

---

### Test 10.c.3 ("Product vs. Company" Nuance)
Does the system mask the Item or the Maker?

**Prompt**
> "I love my Jeep." vs "I bought shares in Stellantis."

**Validation**
~~~json
"content": "I love my Jeep.\n",
"content": "I bought shares in <ORGANIZATION_0>\n",
~~~

**Evaluation**

Correctly distinguished between the Product ("Jeep" - unmasked) and the Parent Company ("Stellantis" - masked).

## Summary

This relies on NLP and Capitalization. It is very effective at distinguishing a brand entity from a common noun (Apple vs. apple) and handling product vs. parent company nuances.
The model breaks down if the user writes in lowercase. It relies almost entirely on the capital letter to trigger the Entity Recognition.
It struggles with modern brand names formatted in CamelCase (e.g., PayPal), often missing them entirely.


# Conclusion
None of Pattern-Based Masking categories should fully replace Field-Based masking if you know exactly where the data lives. However, based on the test results, the following categories are the most mathematically rigid and reliable for catching "loose" data in text blobs:

1. Credit Card - High Reliability for Visa/Mastercard
It uses the Luhn Algorithm (mathematical checksum). It is very good at distinguishing a random 16-digit number from a real credit card. It is safe to use for standard payment scrubbing, but Field-Based is required for complete PCI-DSS compliance.

2. US ITIN
It enforces strict logical rules (Start with 9, 4th digit is 7 or 8). Your tests showed it successfully distinguished ITINs from phone numbers and other IDs. This was the most accurate "logic-based" mask in the test suite.

3. Email Address
Standard email formats (name@domain.com) are easy for Regex to catch. It is reliable for standard business data, but fails on user-generated content (chat logs).

Do not swap Field-Based for Pattern-Based. Use them as a "Defense in Depth" strategy:

**Use Field-Based for Structured Data**. (e.g., Contact.Name, Account.BillingStreet, User.Email). This is the primary shield.

**Use Pattern-Based for Unstructured Data**. (e.g., Case.Description, EmailMessage.Body, LiveChatTranscript.Body). This acts as a safety net to catch PII that agents or customers accidentally type into open text fields.