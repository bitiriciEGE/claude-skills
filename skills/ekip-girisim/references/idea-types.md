# ekip-girisim · idea types

The flow is the same for every idea. This file only sets, by type, what is compared, what "1 unit" means and which extra questions are asked.
The entries are topics to research, not verified rules.

## How to use it

1. Choose one **main type** and, if needed, at most two **secondary types**, and tell the user in one line. Example: if a subscription is sold
   with a device, the main type is hardware and the secondary type is software.
2. Add the rows of the main and secondary types to the G1, G2 and G3 task texts and to the blind-spot list.
3. If there are several sources of income, each is a separate stream in the same finance input file and the Excel file adds up the cash. If one depends
   on another (for example, device buyers who subscribe), the `adet_ay` and `artis_ay` values of the second stream = the first stream's values × conversion rate.
   Enter shared costs and starting cash in one stream only.
4. If no type fits, create a new row with the "Not in the list" questions at the end and mention it in the report.

## Types

| Type | 1 unit in the finance model | Options to compare (G1) | Extra blind-spot questions | First trial without cash | Settle before the pilot |
|---|---|---|---|---|---|
| Hardware, connected device | 1 device (plus 1 customer-month with a subscription) | Ready-made device / white-label manufacturer / own design; chip, sensor, connection, battery; ready-made or own server and interface | Is there a connection where it is used? What if the manufacturer shuts down its server? How long do battery and case last in real conditions? Who is responsible for radio and product conformity? Who does updates? | Demonstration with one sample or a borrowed device, written pilot promise from an interested customer | Radio and product conformity, battery safety, connection on site |
| Buying and selling, import | 1 item | Marketplace / wholesaler / manufacturer / local distributor / second hand; with stock or to order | Is the seller original, is there trademark permission? What happens to returns? What is left if a competitor lists the same product tomorrow? Is there still a profit if exchange rate and shipping change? | A listing for a product already at hand; count real messages and offers | Trademark and sales permission, product safety documents, import cost |
| Handmade, repair, product modification | 1 product or 1 job | Sources of material; service on the customer's own product / finished product / custom-made | How far does the working time drop in series? Who pays for errors and spoiled material? Who is liable for a modified product and its brand? | Portfolio from material at hand, paid job on the customer's own product | Material safety, trademark and design rights, liability for modified products |
| Software, app, AI tool | 1 paying customer-month (or 1 licence) | No-code tool / open source / ready-made service / own code; hosting, API and store fees | Why is the free option not enough for the customer? Do API costs outgrow income as usage rises? What if the platform changes its rules or prices? Which personal data is processed? How many months do customers stay? | Clickable draft or a service done by hand, sign-ups and promises to pay | Personal data, payment and subscription rules, commercial terms of the services used |
| Service, consulting, freelance, agency | 1 job, project or billed hour | Alone / subcontractor / package; tools and certificates needed | Are sales and meeting hours in the price? Does it depend on one customer? Who is liable for errors? Is a professional licence needed? | A small paid job among acquaintances, sample work | Professional and business licence, insurance, field-specific permits (flying, site access) |
| Content, education, digital product | 1 sale, 1 participant or 1 sponsored piece | Own site / course platform / marketplace; live or recorded | How many months of content before there is income? Are the rights to images, music and sources clear? Who has the customer list if the algorithm changes? | Small paid live session or presale | Copyright, images of people, advertising disclosure |
| Food, drink, cosmetics | 1 portion or 1 pack | Home production / rented kitchen / contract manufacturer; ingredients and packaging | Is the production site licensed? Shelf life and cold chain? Allergens and labels? How much stays unsold? | Survey of price and pre-orders; no sales before permits are clear | Production site permit, hygiene, allergens and labels, shelf life |
| Shop, workshop, local business | 1 customer visit or 1 average receipt | Rent / shared space / stall / mobile / takeover; equipment new, used, rented | How is demand measured before signing a lease? How many years does the contract bind? Is this use allowed there? How many months of costs before opening? | One-day stall, shared space, counting in the area | Permitted use, lease term and exit conditions, break-even at capacity |
| Marketplace, brokerage, platform | 1 completed transaction (income = commission) | Ready-made platform / matching by hand / own platform | Which side is brought in first? Why would the parties not deal outside the platform? Which licence is needed to hold payments? Who settles disputes? | Match both sides by hand and take a commission | Who holds the payment and the licence for it, returns and disputes |
| Rental, sharing, vending | 1 rental or 1 device-month | Buying / leasing / revenue share with the owner | What is the utilisation? Who pays for damage, insurance and maintenance? How many days does it stand idle? | A few rentals with a product at hand or borrowed | Insurance, damage and deposit terms |
| Event, tournament | 1 participant (1 month in Excel = 1 event) | Rented hall / shared / open air; ticket, sponsor or institution pays | Below how many sign-ups is it cancelled? What is the date for cancellations and refunds? Is there a competing event that day? Who handles supervision and emergencies? | Pre-registration with date and price; no hall before the minimum is reached | Event permit, insurance, parental consent and supervision for children, use of images |
| Farming, livestock, production, energy | 1 kg, 1 animal, 1 batch or 1 kWh | Own production / contract / toll manufacturing; machinery new, used, shared | How does the season affect cash? What if yields drop? Is there a subsidy, and when is it paid? Who installs and maintains on site? | Small joint trial with one producer or business, letter of intent from a buyer | Land, animal health or grid permit; subsidy conditions; site safety |

## Architecture by type (second stage)

- **Device, software, platform:** components, data flow, hosting, ready-made and own interface, security, maintenance, exit plan if a provider closes.
- **Product, food, farming:** supply, production, quality control, stock, orders, delivery, returns and spoiled goods.
- **Service, content, local business, event:** finding customers, offer, calendar, delivery, payment, repeat sales. Do not build software if ready-made tools are enough.

## Not in the list

Who pays, for what and how often? What exactly is delivered in one sale (= 1 unit)? What is spent directly on that unit?
What is spent every month even without customers? Which permit or skill is required before the first sale?
What is the smallest real trial without spending money?
