#include <libxml/HTMLparser.h>
#include <libxml/xpath.h>
#include <libxml/uri.h>
#include <stdio.h>
#include <string.h>

// The caller bounds input to 8 MiB. Never load external resources.
int extract_dom(const char *data, size_t n, const char *url, const char *xpath, int links) {
    htmlDocPtr doc = htmlReadMemory(data, (int)n, url, "UTF-8", HTML_PARSE_NONET | HTML_PARSE_NOERROR | HTML_PARSE_NOWARNING);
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
