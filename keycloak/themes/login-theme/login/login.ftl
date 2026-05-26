<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Login</title>

  <script>
    window.__KC__ = {
      loginAction: "${url.loginAction?js_string}",
      error: "${((message.summary)!'')?js_string}",
      registerUrl: "${(url.registrationUrl!'')?js_string}",
      casLoginUrl: "<#if social?? && social.providers?has_content><#list social.providers as p><#if (p.alias!'')?lower_case == 'cas'>${p.loginUrl?js_string}<#break></#if></#list></#if>",
      socialProviders: [
        <#if realm.password && social?? && social.providers?has_content>
          <#list social.providers as p>
            {
              alias: "${p.alias?js_string}",
              displayName: "${p.displayName?js_string}",
              loginUrl: "${p.loginUrl?js_string}",
              iconClasses: "${(p.iconClasses!'')?js_string}"
            }<#if p_has_next>,</#if>
          </#list>
        </#if>
      ]
    };
  </script>

  <link rel="stylesheet" href="${url.resourcesPath}/app/assets/login-dist/assets/index-BpSgQZlw.css">
</head>

<body>
    <div id="root"></div>
  <script src="${url.resourcesPath}/app/assets/login-dist/assets/index-nfoCXeNA.js"></script>
</body>
</html>