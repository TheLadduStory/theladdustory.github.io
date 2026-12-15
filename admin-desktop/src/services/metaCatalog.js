/**
 * The Laddu Story — Meta Commerce Manager Product Catalog Generator
 * Builds Meta-compliant XML (RSS 2.0) and CSV feeds directly from active catalog SKUs,
 * prioritized multi-images (#1 primary + #2..#5), MOQ weight options, and deep-links.
 */

export const DEFAULT_STORE_BASE_URL = 'https://theladdustory.in';

export const sanitizeMetaDescription = (raw = '') => {
  return String(raw || '')
    .replace(/diabetic[- ]friendly/gi, 'zero refined sugar recipe')
    .replace(/diabetic/gi, 'low glycemic style')
    .replace(/maternal healing|lactation support|postpartum recovery/gi, 'traditional warm family recipe')
    .replace(/joint care|joint support/gi, 'traditional Ayurvedic pantry classic')
    .replace(/\s+/g, ' ')
    .trim();
};

export const toAbsoluteMetaImageUrl = (rawImg, baseUrl = DEFAULT_STORE_BASE_URL) => {
  const clean = String(rawImg || '').trim();
  if (!clean) return null;
  if (/^data:image\//i.test(clean)) return null; // Meta rejects inline base64 data URIs
  if (/^https?:\/\//i.test(clean)) return clean;
  const cleanBase = String(baseUrl || DEFAULT_STORE_BASE_URL).replace(/\/+$/, '');
  const cleanPath = clean.replace(/^\/+/, '');
  return `${cleanBase}/${cleanPath}`;
};

export const getMetaWeightVariants = (product) => {
  if (!product) return [];
  if (product.isMunchy) {
    return [
      { key: 'OPT1', weight: product.w1 || '100g', price: Number(product.p500 || 275) },
      { key: 'OPT2', weight: product.w2 || '200g', price: Number(product.p1k || 550) }
    ];
  }
  const p500 = Number(product.p500 || 0);
  const p1k = Number(product.p1k || (p500 * 2));
  const p250 = Number(product.p250 || Math.round(p1k / 4) || Math.round(p500 / 2));
  const w0 = product.w0 || '250g';
  const w1 = product.w1 || '500g';
  const w2 = product.w2 || '1 Kg';

  if (product.moq === '250g') {
    return [
      { key: 'OPT0', weight: w0, price: p250 },
      { key: 'OPT1', weight: w1, price: p500 },
      { key: 'OPT2', weight: w2, price: p1k }
    ];
  }
  return [
    { key: 'OPT1', weight: w1, price: p500 },
    { key: 'OPT2', weight: w2, price: p1k }
  ];
};

export const expandCatalogToMetaItems = (products = [], baseUrl = DEFAULT_STORE_BASE_URL, options = {}) => {
  const { includeArchived = false } = options || {};
  const cleanBase = String(baseUrl || DEFAULT_STORE_BASE_URL).replace(/\/+$/, '');
  const fallbackLogo = `${cleanBase}/images/TheLadduStory_Logo.jpg`;
  const items = [];
  let inlineBase64SkippedCount = 0;

  (products || [])
    .filter((p) => p && (includeArchived || p.isActive !== false))
    .forEach((product) => {
      const isItemActive = product.isActive !== false;
      const rawImgs = Array.isArray(product.images) && product.images.length > 0
        ? product.images
        : [product.image].filter(Boolean);

      const publicImgs = [];
      rawImgs.forEach((src) => {
        if (/^data:image\//i.test(String(src || ''))) {
          inlineBase64SkippedCount += 1;
        }
        const abs = toAbsoluteMetaImageUrl(src, cleanBase);
        if (abs && !publicImgs.includes(abs)) publicImgs.push(abs);
      });

      const primaryImage = publicImgs[0] || fallbackLogo;
      const additionalImages = publicImgs.slice(1, 6);

      const descParts = [
        product.desc || product.description || '',
        product.benefit ? `Crafted notes: ${sanitizeMetaDescription(product.benefit)}` : '',
        'Handcrafted in Bangalore with 100% Pure Desi Cow Ghee & Unrefined Jaggery. Zero White Sugar.'
      ].filter(Boolean);
      const cleanDescription = sanitizeMetaDescription(descParts.join(' • '));

      const variants = getMetaWeightVariants(product);
      variants.forEach((v) => {
        const cleanCode = String(v.weight).toUpperCase().replace(/[^A-Z0-9]+/g, '');
        const variantId = `${product.sku}-${cleanCode}`;
        const availability = product.stockStatus === 'OUT_OF_STOCK' ? 'out of stock' : 'in stock';
        const deepLink = `${cleanBase}/?source=meta_shop&sku=${encodeURIComponent(product.sku)}&weight=${encodeURIComponent(v.weight)}`;

        items.push({
          id: variantId,
          item_group_id: product.sku,
          title: `${product.name} (${v.weight})`,
          description: cleanDescription,
          availability,
          condition: 'new',
          price: `${Number(v.price || 0).toFixed(2)} INR`,
          link: deepLink,
          image_link: primaryImage,
          additional_image_link: additionalImages.join(','),
          additionalImagesList: additionalImages,
          brand: 'The Laddu Story',
          google_product_category: 'Food, Beverages & Tobacco > Food Items > Snack Foods',
          size: v.weight,
          status: isItemActive ? 'active' : 'archived'
        });
      });
    });

  return { items, inlineBase64SkippedCount };
};

const escapeXml = (str = '') =>
  String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');

export const generateMetaCatalogXML = (products = [], baseUrl = DEFAULT_STORE_BASE_URL) => {
  const cleanBase = String(baseUrl || DEFAULT_STORE_BASE_URL).replace(/\/+$/, '');
  const { items, inlineBase64SkippedCount } = expandCatalogToMetaItems(products, cleanBase);

  const itemXml = items
    .map((item) => {
      const extraImagesXml = (item.additionalImagesList || [])
        .map((url) => `      <g:additional_image_link>${escapeXml(url)}</g:additional_image_link>`)
        .join('\n');
      return `    <item>
      <g:id>${escapeXml(item.id)}</g:id>
      <g:item_group_id>${escapeXml(item.item_group_id)}</g:item_group_id>
      <g:title>${escapeXml(item.title)}</g:title>
      <g:description>${escapeXml(item.description)}</g:description>
      <g:link>${escapeXml(item.link)}</g:link>
      <g:image_link>${escapeXml(item.image_link)}</g:image_link>
${extraImagesXml ? `${extraImagesXml}\n` : ''}      <g:brand>${escapeXml(item.brand)}</g:brand>
      <g:condition>${escapeXml(item.condition)}</g:condition>
      <g:availability>${escapeXml(item.availability)}</g:availability>
      <g:status>${escapeXml(item.status || 'active')}</g:status>
      <g:price>${escapeXml(item.price)}</g:price>
      <g:size>${escapeXml(item.size)}</g:size>
      <g:google_product_category>${escapeXml(item.google_product_category)}</g:google_product_category>
    </item>`;
    })
    .join('\n');

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss xmlns:g="http://base.google.com/ns/1.0" version="2.0">
  <channel>
    <title>The Laddu Story — Official Product Catalog</title>
    <link>${escapeXml(cleanBase)}</link>
    <description>Pure Desi Cow Ghee &amp; Unrefined Jaggery Artisanal Laddus and Savory Munchies — Bangalore</description>
${itemXml}
  </channel>
</rss>
`;

  return { xml, count: items.length, inlineBase64SkippedCount };
};

const escapeCsv = (val = '') => {
  const s = String(val ?? '');
  if (/[",\n\r]/.test(s)) {
    return `"${s.replace(/"/g, '""')}"`;
  }
  return s;
};

export const generateMetaCatalogCSV = (products = [], baseUrl = DEFAULT_STORE_BASE_URL) => {
  const cleanBase = String(baseUrl || DEFAULT_STORE_BASE_URL).replace(/\/+$/, '');
  const { items, inlineBase64SkippedCount } = expandCatalogToMetaItems(products, cleanBase);
  const headers = [
    'id',
    'title',
    'description',
    'availability',
    'condition',
    'price',
    'link',
    'image_link',
    'additional_image_link',
    'brand',
    'google_product_category',
    'item_group_id',
    'size',
    'status'
  ];

  const rows = items.map((item) => headers.map((h) => escapeCsv(item[h])).join(','));
  const csv = [headers.join(','), ...rows].join('\r\n');
  return { csv, count: items.length, inlineBase64SkippedCount };
};
