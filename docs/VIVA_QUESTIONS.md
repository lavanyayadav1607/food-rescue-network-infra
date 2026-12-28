# Viva preparation · 45 questions and answers

## Requirements and design

1. **What problem does the project solve?** It coordinates a time-limited donation, an exclusive claim and a traceable pickup.
2. **Why a DBMS?** Shared constraints and transactions protect simultaneous updates by different users.
3. **Who can log in?** An administrator or an NGO user. Donors and volunteers are records.
4. **What is the primary SDG?** SDG 9, because reliable digital infrastructure coordinates redistribution. SDGs 2 and 12 are related.
5. **What are the tiers?** Browser UI, Flask application and MySQL storage.
6. **Why use InnoDB?** It provides transactions, row locks, foreign keys and recovery.
7. **What does an ER diagram represent?** Entities, attributes, relationships, participation and cardinality.
8. **Which entity is weak?** FOOD_ITEM needs donation_id in addition to its partial key item_no.
9. **Which relationship is identifying?** A donation contains its numbered items. Its key forms part of each child key.
10. **What is disjoint specialization?** A donor is either a restaurant or an event hall. Fixed subtype values and a composite FK prevent both.
11. **What is total specialization?** Every donor should have one subtype. The application inserts both in one transaction.
12. **Why separate PICKUP?** It represents an optional event, avoids empty fields on active claims and stores the collecting volunteer.

## Keys, normalization and queries

13. **What is a candidate key?** A minimal attribute set that uniquely identifies a row. Username and user_id are candidates in APP_USER.
14. **What is a primary key?** The chosen unique, mandatory identifier.
15. **What does a foreign key guarantee?** A non-null reference must name an existing parent key.
16. **Why store phone and FSSAI as text?** They are identifiers. Arithmetic is irrelevant and leading zeroes matter.
17. **Why DECIMAL for quantity?** It represents fixed decimal places exactly. The form accepts up to two.
18. **What does 1NF change?** Each food item occupies a separate row with atomic values.
19. **What does 2NF change?** Donation expiry leaves the item row because it depends only on donation_id.
20. **What does 3NF change?** Donor name belongs in DONOR because donation_id determines donor_id, which determines the name.
21. **What is an update anomaly?** Duplicated donor phone values could disagree after a partial update.
22. **Why repeat donor_type in subtypes?** The fixed value makes the composite foreign key enforce disjointness.
23. **Where is cascade used?** Deleting an eligible donation deletes dependent FOOD_ITEM rows. Claim references prevent deleting claimed donations.
24. **Why LEFT JOIN on pickup?** It keeps active and cancelled claims in the result even without a pickup.
25. **How is a vegetarian-only filter implemented?** Reject the entire donation if any line has is_veg equal to zero.
26. **Why can COUNT(*) be misleading?** Joining one parent to three items gives three rows. Count parents separately or use COUNT(DISTINCT donation_id).
27. **What is HAVING for?** It filters aggregate groups, such as donors with two or more offers.
28. **How do we include inactive NGOs in the mean?** Divide the claim count by the count of the entire NGO table.
29. **Why keep quantities separate?** A kilogram, a plate and a packet measure different things.
30. **What does EXPLAIN reveal?** The optimizer’s access path, selected index and estimated row count.

## Transactions and implementation

31. **How is a claim protected?** Lock the donation and NGO, validate, insert, synchronize status and commit. A unique generated key provides a second check.
32. **Why can the same NGO race itself?** Two different offers lock different donation rows. Locking the same NGO serializes its daily limit check.
33. **Why do cancelled claims generate NULL?** MySQL permits several NULLs under a unique index, preserving history and allowing a new claim.
34. **What counts toward daily capacity?** Active and picked-up claims created during the current IST calendar day.
35. **What happens after the expiry of an active claim?** It displays as overdue. Pickup fails. Cancellation changes the donation to EXPIRED.
36. **What is a trigger?** Automatic logic on a table event. A pickup insert causes a claim update and a donation transition.
37. **What is a stored procedure?** A named server routine. sp_claim_donation defines transaction boundaries and handles errors.
38. **What does SIGNAL do?** It raises a controlled SQL error. The procedure rolls back and Flask translates it to a safe message.
39. **What are ACID properties?** Atomicity, consistency, isolation and durability. Examples are registration rollback, valid FKs, isolated claims and a committed pickup.
40. **How are deadlocks handled?** Consistent lock order reduces their likelihood. Roll back on error and ask the user to retry.
41. **How is cross-NGO access prevented?** Resolve membership from the session user and restrict queries and allocation calls to that NGO.
42. **How are passwords protected?** Werkzeug generates a salted hash. The application verifies it during login.
43. **How are CSRF and injection addressed?** Require a session-bound token on writes, bind SQL parameters and restrict structural SQL choices to server-defined values.
44. **Why React with Jinja?** Flask controls routes and renders the shell. React manages dynamic item rows, discovery, charts, notifications and lab results without another running web service.
45. **How does the lab demonstrate isolation?** Two independent connections compete after a shared gate opens. The UI shows both actual outcomes and a fresh query of the final row.
