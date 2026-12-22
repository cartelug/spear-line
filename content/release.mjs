// Where the public site lives and whether search engines may list it.
// The static site is live on GitHub Pages and takes enquiries by WhatsApp and email (no Node server),
// so it can be listed now. When the spearline.africa domain is connected, change origin here and rebuild.
// SITE_ORIGIN and SITE_LAUNCH in the environment still override these (SITE_LAUNCH=0 hides the site again).
export const release = {
  origin: 'https://cartelug.github.io/spear-line',
  searchVisible: true
};
