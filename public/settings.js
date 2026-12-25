/* ------------------------------------------------------------------------------------------------
   Website settings. Change a word between the quote marks, save, and the website follows within a minute.
   On GitHub: open this file, press the pencil, change it, press "Commit changes".
   ------------------------------------------------------------------------------------------------ */
window.STG = {

  /* The 3D design on the home page.
     'loop'     it plays by itself, round and round, with no scrolling
     'scroll'   the visitor's scrolling plays it
     'picture'  it stands still, with all its cards out                                              */
  design3d: 'loop',

  /* The line at the very top of the home page. It shows from its first day until its last moment, then goes by itself.
     To take it off now, write  show: false                                                           */
  notice: [
    { show: true, from: '2026-12-20', until: '2027-01-04T16:00',
      en: 'Subsidy registrations reopen on 4 January, 4 PM. Get your roof checked before that.',
      hi: 'सब्सिडी के रजिस्ट्रेशन 4 जनवरी, शाम 4 बजे फिर खुलेंगे। उससे पहले अपनी छत दिखवा लीजिए।' },
    { show: true, from: '2027-01-04T16:00', until: '2027-03-15',
      en: 'The central solar subsidy runs until 31 March 2027. Book your visit in time.',
      hi: 'केंद्र की सोलर सब्सिडी 31 मार्च 2027 तक है। विज़िट समय पर बुक कर लीजिए।' }
  ],

  /* Bookings. Paste the Make.com webhook link here and every booking goes there.
     While it is empty, the last tap of the form opens WhatsApp with the whole booking written out.   */
  bookingLink: '',

  /* Surya Kavach. What is left empty is not shown anywhere on the website.
     perUnit: rupees paid for every missing unit, for example '8'
     price:   for example '₹14,999 for 5 years'                                                       */
  kavach: { perUnit: '', price: '' }
};
