/**
 * The Laddu Story — Meta Pixel + Conversions API (CAPI) Hybrid Telemetry
 * Strictly fires only on Customer Storefront routes (never on ?staff / OMS views).
 * Supports deduplication via matching event_id between Browser Pixel (fbq) and Server CAPI.
 */

const META_SETTINGS_LS_KEY = 'tls_meta_suite_config';

let currentMetaConfig = {
  pixelId: import.meta.env?.VITE_META_PIXEL_ID || '1370264445137342',
  capiEndpoint: import.meta.env?.VITE_META_CAPI_ENDPOINT || 'https://xhxepdlaqifqtfoaqrae.supabase.co/functions/v1/meta-capi',
  testEventCode: ''
};

let initializedPixelId = '';
let lastPageViewKey = '';

try {
  const saved = localStorage.getItem(META_SETTINGS_LS_KEY);
  if (saved) {
    const parsed = JSON.parse(saved);
    if (parsed && typeof parsed === 'object') {
      currentMetaConfig = {
        pixelId: parsed.pixelId || currentMetaConfig.pixelId,
        capiEndpoint: parsed.capiEndpoint || currentMetaConfig.capiEndpoint,
        testEventCode: parsed.testEventCode || ''
      };
    }
  }
} catch (e) {}

const isStaffSessionContext = () => {
  if (typeof window === 'undefined') return true;
  const search = window.location.search || '';
  const hash = window.location.hash || '';
  return (
    /(^|[?&])(staff|oms|admin)(=|&|$)/i.test(search) ||
    /(^|[#/])(staff|oms|admin)(\?|$|\/)/i.test(hash)
  );
};

const readCookie = (name) => {
  if (typeof document === 'undefined') return '';
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : '';
};

export const getStoredAttribution = () => {
  if (typeof window === 'undefined') return {};
  try {
    const raw = sessionStorage.getItem('tls_meta_attribution');
    const parsed = raw ? JSON.parse(raw) : {};
    return {
      source: parsed.source || sessionStorage.getItem('tls_traffic_source') || '',
      utmMedium: parsed.utmMedium || '',
      utmCampaign: parsed.utmCampaign || '',
      utmContent: parsed.utmContent || '',
      fbclid: parsed.fbclid || '',
      fbp: readCookie('_fbp'),
      fbc: readCookie('_fbc') || (parsed.fbclid ? `fb.1.${Date.now()}.${parsed.fbclid}` : '')
    };
  } catch (e) {
    return {};
  }
};

export const captureAttributionFromUrl = () => {
  if (typeof window === 'undefined') return null;
  try {
    const params = new URLSearchParams(window.location.search);
    const source = params.get('source') || params.get('utm_source') || params.get('ref') || '';
    const utmMedium = params.get('utm_medium') || '';
    const utmCampaign = params.get('utm_campaign') || '';
    const utmContent = params.get('utm_content') || '';
    const fbclid = params.get('fbclid') || '';

    if (source || utmMedium || utmCampaign || utmContent || fbclid) {
      const existing = getStoredAttribution();
      const next = {
        source: (source || existing.source || '').trim().toUpperCase(),
        utmMedium: utmMedium || existing.utmMedium || '',
        utmCampaign: utmCampaign || existing.utmCampaign || '',
        utmContent: utmContent || existing.utmContent || '',
        fbclid: fbclid || existing.fbclid || ''
      };
      sessionStorage.setItem('tls_meta_attribution', JSON.stringify(next));
      if (next.source) {
        sessionStorage.setItem('tls_traffic_source', next.source);
      }
      if (fbclid && typeof document !== 'undefined' && !readCookie('_fbc')) {
        const fbcVal = `fb.1.${Date.now()}.${fbclid}`;
        document.cookie = `_fbc=${encodeURIComponent(fbcVal)}; path=/; max-age=7776000; SameSite=Lax`;
      }
      return next;
    }
  } catch (e) {}
  return getStoredAttribution();
};

const sha256Hex = async (value) => {
  if (!value || typeof crypto === 'undefined' || !crypto.subtle) return '';
  try {
    const normalized = String(value).trim().toLowerCase();
    const bytes = new TextEncoder().encode(normalized);
    const hashBuffer = await crypto.subtle.digest('SHA-256', bytes);
    return Array.from(new Uint8Array(hashBuffer))
      .map((b) => b.toString(16).padStart(2, '0'))
      .join('');
  } catch (e) {
    return '';
  }
};

export const configureMetaTracking = (cfg = {}) => {
  currentMetaConfig = {
    pixelId: ((cfg.pixelId && cfg.pixelId.trim()) || currentMetaConfig.pixelId || '1370264445137342').trim(),
    capiEndpoint: ((cfg.capiEndpoint && cfg.capiEndpoint.trim()) || currentMetaConfig.capiEndpoint || 'https://xhxepdlaqifqtfoaqrae.supabase.co/functions/v1/meta-capi').trim(),
    testEventCode: (cfg.testEventCode !== undefined ? cfg.testEventCode : currentMetaConfig.testEventCode || '').trim()
  };

  try {
    localStorage.setItem(META_SETTINGS_LS_KEY, JSON.stringify(currentMetaConfig));
  } catch (e) {}

  if (!currentMetaConfig.pixelId || isStaffSessionContext()) return false;
  return ensurePixelLoaded(currentMetaConfig.pixelId);
};

export const getMetaTrackingConfig = () => ({ ...currentMetaConfig });

const ensurePixelLoaded = (pixelId) => {
  if (typeof window === 'undefined' || !pixelId || isStaffSessionContext()) return false;

  if (!window.fbq) {
    (function (f, b, e, v, n, t, s) {
      if (f.fbq) return;
      n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n;
      n.push = n;
      n.loaded = true;
      n.version = '2.0';
      n.queue = [];
      t = b.createElement(e);
      t.async = true;
      t.src = v;
      s = b.getElementsByTagName(e)[0];
      if (s && s.parentNode) s.parentNode.insertBefore(t, s);
      else b.head.appendChild(t);
    })(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
  }

  if (initializedPixelId !== pixelId) {
    const pvKey = `${pixelId}:${window.location.href}`;
    if (window.__TLS_HEAD_PIXEL_ID__ === pixelId) {
      initializedPixelId = pixelId;
      if (lastPageViewKey !== pvKey) {
        lastPageViewKey = pvKey;
        sendCapiRelay('PageView', window.__TLS_HEAD_PV_EVENT_ID__ || `pv_${Date.now()}`, {}, {});
      }
      return true;
    }
    window.fbq('init', pixelId);
    initializedPixelId = pixelId;
    if (lastPageViewKey !== pvKey) {
      lastPageViewKey = pvKey;
      trackMetaEvent('PageView', {}, {}, `pv_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`);
    }
  }
  return true;
};

const sendCapiRelay = async (eventName, eventId, customData = {}, userInfo = {}) => {
  const endpoint = currentMetaConfig.capiEndpoint;
  if (!endpoint || isStaffSessionContext()) return;

  try {
    const cleanPhone = (userInfo.phone || '').replace(/\D/g, '').slice(-10);
    const e164Phone = cleanPhone.length === 10 ? `91${cleanPhone}` : '';
    const firstName = (userInfo.name || '').trim().split(/\s+/)[0] || '';
    const [hashedPhone, hashedFirstName] = await Promise.all([
      e164Phone ? sha256Hex(e164Phone) : Promise.resolve(''),
      firstName ? sha256Hex(firstName) : Promise.resolve('')
    ]);

    const attr = getStoredAttribution();
    const userData = {};
    if (hashedPhone) userData.ph = [hashedPhone];
    if (hashedFirstName) userData.fn = [hashedFirstName];
    if (attr.fbp) userData.fbp = attr.fbp;
    if (attr.fbc) userData.fbc = attr.fbc;

    const payload = {
      pixel_id: currentMetaConfig.pixelId || undefined,
      test_event_code: currentMetaConfig.testEventCode || undefined,
      event_name: eventName,
      event_id: eventId,
      event_time: Math.floor(Date.now() / 1000),
      action_source: 'website',
      event_source_url: typeof window !== 'undefined' ? window.location.href : 'https://theladdustory.in/',
      user_data: userData,
      custom_data: customData
    };

    fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      keepalive: true
    }).catch(() => {});
  } catch (e) {}
};

export const trackMetaEvent = (eventName, customData = {}, userInfo = {}, explicitEventId = '') => {
  if (isStaffSessionContext()) return;
  const pixelId = currentMetaConfig.pixelId;
  if (!pixelId && !currentMetaConfig.capiEndpoint) return;

  const eventId = explicitEventId || `${eventName.toLowerCase()}_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;

  if (pixelId && ensurePixelLoaded(pixelId) && typeof window !== 'undefined' && typeof window.fbq === 'function') {
    try {
      window.fbq('track', eventName, customData, { eventID: eventId });
    } catch (e) {}
  }

  sendCapiRelay(eventName, eventId, customData, userInfo);
};

const formatMetaVariantId = (sku, weightLabel = '') => {
  const cleanWeight = String(weightLabel || '').toUpperCase().replace(/[^A-Z0-9]+/g, '');
  return cleanWeight ? `${sku}-${cleanWeight}` : String(sku || '');
};

export const trackViewContent = (product, weightLabel = '', price = 0) => {
  if (!product) return;
  const variantId = formatMetaVariantId(product.sku, weightLabel);
  trackMetaEvent('ViewContent', {
    content_ids: [variantId, product.sku].filter((v, i, a) => v && a.indexOf(v) === i),
    content_name: product.name,
    content_category: product.category || 'LADDU',
    content_type: 'product',
    value: Number(price || product.p500 || 0),
    currency: 'INR'
  });
};

export const trackAddToCart = (cartItem) => {
  if (!cartItem) return;
  const variantId = formatMetaVariantId(cartItem.sku, cartItem.cleanWeight);
  trackMetaEvent('AddToCart', {
    content_ids: [variantId],
    content_name: cartItem.name,
    content_type: 'product',
    contents: [{ id: variantId, quantity: Number(cartItem.qty || 1), item_price: Number(cartItem.unitPrice || 0) }],
    value: Number(cartItem.unitPrice || 0) * Number(cartItem.qty || 1),
    currency: 'INR'
  });
};

export const trackInitiateCheckout = (cartItems = [], totalAmount = 0) => {
  if (!cartItems || cartItems.length === 0) return;
  const contents = cartItems.map((i) => ({
    id: formatMetaVariantId(i.sku, i.cleanWeight),
    quantity: Number(i.qty || 1),
    item_price: Number(i.unitPrice || 0)
  }));
  trackMetaEvent('InitiateCheckout', {
    content_ids: contents.map((c) => c.id),
    contents,
    content_type: 'product',
    num_items: cartItems.reduce((sum, i) => sum + Number(i.qty || 1), 0),
    value: Number(totalAmount || 0),
    currency: 'INR'
  });
};

export const trackPurchase = (order, userInfo = {}) => {
  if (!order || !order.orderId) return;
  const contents = (order.items || []).map((i) => ({
    id: formatMetaVariantId(i.sku, i.cleanWeight),
    quantity: Number(i.qty || 1),
    item_price: Number(i.unitPrice || 0)
  }));
  trackMetaEvent(
    'Purchase',
    {
      content_ids: contents.map((c) => c.id),
      contents,
      content_type: 'product',
      num_items: (order.items || []).reduce((sum, i) => sum + Number(i.qty || 1), 0),
      value: Number(order.total || 0),
      currency: 'INR',
      order_id: order.orderId
    },
    { phone: userInfo.phone || order.phone, name: userInfo.name || order.name },
    `purchase_${order.orderId}`
  );
};

export const trackLead = (leadPayload = {}) => {
  trackMetaEvent(
    'Lead',
    {
      content_name: leadPayload.occasion || 'Corporate Gifting Inquiry',
      content_category: 'B2B_CORPORATE_GIFTING',
      value: Number(leadPayload.boxCount || 50) * 500,
      currency: 'INR'
    },
    { phone: leadPayload.phone, name: leadPayload.name }
  );
};
