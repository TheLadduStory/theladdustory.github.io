// Supabase Edge Function: Live Meta Commerce Manager Product Catalog Feed (XML / CSV)
// Deploy: supabase functions deploy meta-catalog-feed --no-verify-jwt
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const BASE_URL = Deno.env.get('STORE_BASE_URL') || 'https://theladdustory.in';

const sanitizeMetaText = (raw = '') =>
  String(raw || '')
    .replace(/diabetic[- ]friendly/gi, 'zero refined sugar recipe')
    .replace(/diabetic/gi, 'low glycemic style')
    .replace(/maternal healing|lactation support|postpartum recovery/gi, 'traditional warm family recipe')
    .replace(/joint care|joint support/gi, 'traditional Ayurvedic pantry classic')
    .replace(/\s+/g, ' ')
    .trim();

const toAbsoluteUrl = (rawImg: string) => {
  const clean = String(rawImg || '').trim();
  if (!clean || /^data:image\//i.test(clean)) return null;
  if (/^https?:\/\//i.test(clean)) return clean;
  return `${BASE_URL.replace(/\/+$/, '')}/${clean.replace(/^\/+/, '')}`;
};

const escapeXml = (s = '') =>
  String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');

const escapeCsv = (val = '') => {
  const s = String(val ?? '');
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

Deno.serve(async (req) => {
  const url = new URL(req.url);
  const format = (url.searchParams.get('format') || 'xml').toLowerCase();

  const supabaseUrl = Deno.env.get('SUPABASE_URL')!;
  const supabaseKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || Deno.env.get('SUPABASE_ANON_KEY')!;
  const supabase = createClient(supabaseUrl, supabaseKey);

  const [{ data: products, error }, { data: settingsRow }, { data: cfgCust }] = await Promise.all([
    supabase.from('products').select('*').order('id', { ascending: true }),
    supabase.from('store_settings').select('config').eq('id', 'default').maybeSingle(),
    supabase.from('customers').select('address').eq('phone', '__TLS_STORE_CONFIG__').maybeSingle()
  ]);

  if (error) {
    return new Response(JSON.stringify({ error: error.message }), {
      status: 500,
      headers: { 'Content-Type': 'application/json' }
    });
  }

  let storeConfig: any = settingsRow?.config || null;
  if (!storeConfig && cfgCust?.address) {
    try { storeConfig = JSON.parse(cfgCust.address); } catch (_) {}
  }
  const productMeta = storeConfig?.productMeta || {};
  const fallbackLogo = `${BASE_URL}/images/TheLadduStory_Logo.jpg`;

  const items: any[] = [];
  for (const p of products || []) {
    const meta = productMeta[p.sku] || {};
    const isActive = p.is_active !== undefined ? p.is_active !== false : meta.isActive !== false;

    const rawImgs: string[] = [];
    const candidateImgs = Array.isArray(p.images) && p.images.length > 0
      ? p.images
      : (Array.isArray(meta.images) && meta.images.length > 0 ? meta.images : [p.image]);
    for (const img of [...candidateImgs, p.image]) {
      const abs = toAbsoluteUrl(img);
      if (abs && !rawImgs.includes(abs)) rawImgs.push(abs);
    }

    const primaryImg = rawImgs[0] || fallbackLogo;
    const extraImgs = rawImgs.slice(1, 6);
    const availability = p.stock_status === 'OUT_OF_STOCK' ? 'out of stock' : 'in stock';
    const desc = sanitizeMetaText(
      [p.description || '', p.benefit ? `Crafted notes: ${p.benefit}` : '', '100% Pure Desi Cow Ghee & Unrefined Jaggery. Zero White Sugar.']
        .filter(Boolean)
        .join(' • ')
    );

    const p500 = Number(p.p500 || 0);
    const p1k = Number(p.p1k || p500 * 2);
    const p250 = Math.round(p1k / 4) || Math.round(p500 / 2);

    const variants = p.is_munchy
      ? [
          { weight: p.w1 || '100g', price: p500 },
          { weight: p.w2 || '200g', price: p1k }
        ]
      : p.moq === '250g'
        ? [
            { weight: '250g', price: p250 },
            { weight: p.w1 || '500g', price: p500 },
            { weight: p.w2 || '1 Kg', price: p1k }
          ]
        : [
            { weight: p.w1 || '500g', price: p500 },
            { weight: p.w2 || '1 Kg', price: p1k }
          ];

    for (const v of variants) {
      const code = String(v.weight).toUpperCase().replace(/[^A-Z0-9]+/g, '');
      items.push({
        id: `${p.sku}-${code}`,
        item_group_id: p.sku,
        title: `${p.name} (${v.weight})`,
        description: desc,
        availability,
        condition: 'new',
        price: `${Number(v.price).toFixed(2)} INR`,
        link: `${BASE_URL}/?source=meta_shop&sku=${encodeURIComponent(p.sku)}&weight=${encodeURIComponent(v.weight)}`,
        image_link: primaryImg,
        additional_image_link: extraImgs.join(','),
        additionalImgs: extraImgs,
        brand: 'The Laddu Story',
        google_product_category: 'Food, Beverages & Tobacco > Food Items > Snack Foods',
        size: v.weight,
        status: isActive ? 'active' : 'archived'
      });
    }
  }

  if (format === 'csv') {
    const headers = [
      'id', 'title', 'description', 'availability', 'condition', 'price',
      'link', 'image_link', 'additional_image_link', 'brand',
      'google_product_category', 'item_group_id', 'size', 'status'
    ];
    const rows = items.map((i) => headers.map((h) => escapeCsv(i[h])).join(','));
    return new Response([headers.join(','), ...rows].join('\r\n'), {
      status: 200,
      headers: {
        'Content-Type': 'text/csv; charset=utf-8',
        'Cache-Control': 'public, max-age=300',
        'Access-Control-Allow-Origin': '*'
      }
    });
  }

  const xmlItems = items
    .map((item) => {
      const extras = (item.additionalImgs || [])
        .map((u: string) => `      <g:additional_image_link>${escapeXml(u)}</g:additional_image_link>`)
        .join('\n');
      return `    <item>
      <g:id>${escapeXml(item.id)}</g:id>
      <g:item_group_id>${escapeXml(item.item_group_id)}</g:item_group_id>
      <g:title>${escapeXml(item.title)}</g:title>
      <g:description>${escapeXml(item.description)}</g:description>
      <g:link>${escapeXml(item.link)}</g:link>
      <g:image_link>${escapeXml(item.image_link)}</g:image_link>
${extras ? `${extras}\n` : ''}      <g:brand>${escapeXml(item.brand)}</g:brand>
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
    <title>The Laddu Story — Live Meta Product Catalog</title>
    <link>${escapeXml(BASE_URL)}</link>
    <description>Pure Desi Cow Ghee &amp; Unrefined Jaggery Artisanal Laddus and Savory Munchies</description>
${xmlItems}
  </channel>
</rss>`;

  return new Response(xml, {
    status: 200,
    headers: {
      'Content-Type': 'application/xml; charset=utf-8',
      'Cache-Control': 'public, max-age=300',
      'Access-Control-Allow-Origin': '*'
    }
  });
});
