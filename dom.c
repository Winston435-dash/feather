#include <libxml/HTMLparser.h>
#include <libxml/xpath.h>
#include <libxml/uri.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>

// Extracts a charset token ("utf-8", iso-8859-1) from a Content-Type or meta tag.
static int take_charset(const char *p, const char *end, char *out, size_t cap) {
    while (p < end && (*p == ' ' || *p == '\t')) p++;
    if (p >= end || *p != '=') return 0;
    p++;
    while (p < end && (*p == ' ' || *p == '\t')) p++;
    char quote = 0;
    if (p < end && (*p == '"' || *p == '\'')) quote = *p++;
    size_t i = 0;
    while (p < end && i + 1 < cap) {
        char c = *p;
        if (quote) { if (c == quote) break; }
        else if (c == ';' || c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == '>') break;
        out[i++] = c;
        p++;
    }
    out[i] = 0;
    return i > 0;
}

// libxml2 ignores <meta charset> when no encoding is passed, so sniff it here.
static void sniff_encoding(const char *data, size_t n, char *out, size_t cap) {
    out[0] = 0;
    if (n >= 3 && (unsigned char)data[0] == 0xEF && (unsigned char)data[1] == 0xBB && (unsigned char)data[2] == 0xBF) {
        snprintf(out, cap, "UTF-8");
        return;
    }
    size_t lim = n < 4096 ? n : 4096;
    for (size_t i = 0; i + 7 < lim; i++) {
        if (strncasecmp(data + i, "charset", 7) == 0 && take_charset(data + i + 7, data + lim, out, cap)) return;
    }
}

// The caller bounds input to 8 MiB. Never load external resources.
int extract_dom(const char *data, size_t n, const char *url, const char *xpath, int links, const char *encoding) {
    char detected[40];
    const char *enc = (encoding && *encoding) ? encoding : NULL;
    if (!enc) {
        sniff_encoding(data, n, detected, sizeof detected);
        enc = *detected ? detected : NULL;
    }
    htmlDocPtr doc = htmlReadMemory(data, (int)n, url, enc, HTML_PARSE_NONET | HTML_PARSE_NOERROR | HTML_PARSE_NOWARNING);
    if (!doc) return 1;
    xmlXPathContextPtr ctx = xmlXPathNewContext(doc);
    xmlXPathObjectPtr result = ctx ? xmlXPathEvalExpression(BAD_CAST xpath, ctx) : NULL;
    int ok = result && result->type == XPATH_NODESET;
    xmlNodeSetPtr set = ok ? result->nodesetval : NULL;
    for (int i = 0; set && i < set->nodeNr; ++i) {
        xmlChar *text = xmlNodeGetContent(set->nodeTab[i]);
        if (!text) continue;
        xmlChar *href = links ? xmlBuildURI(text, BAD_CAST url) : NULL;
        const char *value = (const char *)(href ? href : text);
        if (value[strspn(value, " \r\n\t")]) puts(value);
        xmlFree(href);
        xmlFree(text);
    }
    xmlXPathFreeObject(result);
    xmlXPathFreeContext(ctx);
    xmlFreeDoc(doc);
    return !ok || fflush(stdout) || ferror(stdout);
}
