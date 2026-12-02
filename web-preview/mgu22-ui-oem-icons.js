/* Exact BMW ID8 climate Fan bitmap payloads decoded from RAMSES 27.0.140.
 * Sidecar IDs are RAMSES .res.ids identities, not PBA FIDs.
 */
(function(root){
  "use strict";
  const assets = Object.freeze({
    fan: Object.freeze({
      src: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFQAAABUCAYAAAAcaxDBAAAFnklEQVR42u1bK5DqShDtdZGReTISiWyLRCKxSCSyr+Q5nkNikVwX2VcikUiejEQizxMzIQM3bBKWenuH6lO1tVW7JCQn/TlOzekJkMBgMBoPBYDAYDAaDwWAwGAwGwxP4iOVCE4COP4h+EmFCRH/9Ivp3RPTzF9GPEdFiRB///CKivz/sqbYhZdAK7SgEOAkoAYy0z3AAqCJtzkApoD2DSgWNARzviFUBVmqkPgSLI2olD0JPQSsFzW5YBc5ipDYi9xytuD2XBSDlmtfS0v93lOxSvmSAOkRdzqC11JG6tEi9izqta+i4Y8TlCtKqWTGQ8JuSmj3RLFKA4NN434OYldQPYvcWTUpAKwGxAoVPPwCAADsBBgrMOxK08YQOpV9RXPvvnEnkxXTBoI2gE+YCjFvqXNWYtj2JOUtQf6NuIkGnLQCkAhQC2gioAChn4BAQfmag+CQti0qLCpD24GYZaNhBjJyegwZyYGAL0KPOnAjoqKBSa2IvDz47Duqh9OjaM66PG8XWmNYBmWsBBh1vYCSgbVACzk2RKqDSR33Zg9BVGKExyaeMQVUKFwLkPaMhQ6Ad0Zz+1f+zHnUUPrKPsdXQSxWdPTp3E6k7uUYppnekii8N3JXQIPInMXX5REBHvgrvL134SEAnvWpHpEGabv3f047RtgtLUEz1c8M3btCXz7cNzjf0D4gBqnRs0aEWDgCqXKgVui1Z/xgM6rr3sqseBrJrqMBKa3mVtXxNqnU9vggwi22VtNFrF33ZlafSbCqXHciUQIadYlzDn300HF4cCZmAcgB7dUvVYwuZA+eLXpFpjEo+KPzbb6xTS6ndJQBIY6ubN5KJr9ZjiygETQAqBFQCROxScg4QPRndqYCGYU0QoIzdWarkDN/LGQXN/OxnLq6hPIIC2PTM0FRB6+Ccym9iJqdcR8fUC++F/D48C6Po4FdUNyRrv+FaEuT4QID0XQZz+d0c5x5nBeZO8tCC78a8cJ6penLmPRrJzh8z7qguEgWJLzcDAViBk4KyPzGqcwGdFTRVYMHASJzJIQpKOkTOSGtTpXOpCUbLTbP4VEFLZyWSsHuwj+b5+dsM8wR0CRyhtIeJcQlWVEcFZgqM2P0uxJWWJpTsHtyS6ylCJm/AaM6gWXDTW6cde3kII26fCBzhanvJrkmGiqJakalGTuiUb+vuQoD8yaYyVZfWYwZm7AyaVJ2Mm7SslHZBdkRL5kZBYXcn9/M9ki92Qg8MqmpbycCmJSoLgJYKbNktJbMXS6OTr8OnGAndaU3mHsCkhZxDMEeqsMFr9eZQrn5pXIROnay62nzcUttC03rrNWOF/IUdudK/eVRNKbDiTtpt+rgKTJeJv9dBRSoD8xfc/yTIgE1MfK6DCy86+pMXf8whiJwMoIM/z16fVwXX83Fdy6PapDupZkTc3VLL/c0u71JxiboOL91C4Klr4kBpZIgs3SuT5NLjuqvoWTfUtnMQ8TMFkp6RmihoKfVIhWNy9YfB8rCPtVb6Gnp60IAGgY4V7b6pIlHQNDj2GJvdNw33dspzWxH5wU6SQSCn9mjXtFPBdTdeo38bA8I9SdMeqZlrPTbWT6LvEiwUAGDj3wSZu3U+TRWkzuhGuIFtKN+3OvsSUql34hU9a92Wu0XSgm/3Rn1qlCigsbv66ypCe3bTqtNrl9RU0BaguTb4nuKaWymg7B18z+qlg777nrby3M65REEjAc0VNFFQ+m7vLKUCOmj9AkHekZwhIt2b9L9YdoF8Wmv3iDvJtfYZiY0dOZA5XaJu5z+fsL3B1RxxuJU5CwXWAD2SMEX95oiR91DmAFTczYJOTqeC2O2R2jMoC+dNlvItnZhBB8U1pT/DTiNzg74bM/emHM3Fac6SgQs7i24okb4OYzAYDAaDwWAwGAwGg8FgMBgMBkMf/AepIFHGm/cfxgAAAABJRU5ErkJggg==",
      name: "icon_Fan_V01.png",
      sidecarId: "f08c872a9b341c7db2d134e3881aa81c",
      pixelFormat: "ARGB1555",
      width: 84, height: 84
    }),
    fanFilled: Object.freeze({
      src: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAFQAAABUCAYAAAAcaxDBAAAFD0lEQVR42u2bbWiVZRjHf9desBcpdaWCyxDbIgKjiGyWMW1qfUitBRl96kMlRURQUhJ9iPyStKIiyw9BRUEQUaRStojUmb0ZS60Pia6cmboyzbm2Nv992D0c45zt3M/LOeeZ9x/G4Jxz3ed6fs/9cr08xyQRlJwqAoIANAANQIMC0AA0AA0KQAPQADQoAA1AA9AANCgADUDPElUlNZCZFcVhSecANYABXWb2b4Jjnz0zVNISSW3ASaATOAD0SOqQ9KGkhyRdXA6OJvKXso/zJQ1obPVJWidpaqlYZGWG3l3gaqoGVgI/SVoUDqX8OuX5+Rpgo6TmADS3volgUw28I2luMR21pPa/NE95d9gcdie7r34FrjSz7nDKn7lZR4H2iOaXAo+PqxkqaRKwHGgAal38uwfYDmwys1MFzJ61wGMR3fsbmG5mvWnP0FTDJkkXSmqR1DNKqPOnpFWSKsfwc7HiaWkxWKQGVNINkjo9LniLpJpRLvZ8Sf0xgD6b2ThU0p3AF8AMD7P5QJuk2jxbSjfwYwy3pmcybJK0EHjXhS2+uhxolXRBnvd3xHDtdOaASpocA+ZwqC/meW97jHH3ZHGGPgVMS2CceyXNy/H6dzHG3JapsAmYCBxy/5PQB2bWPGIFVLk01HcF7DKzOVkL7JcmCBNg2chT38z6gY4IY63OYi6/MGHfKoFbc7x+zHOc18xsQxaBXpWCf8tHxqJAnYf9J8DDWa021afg3+2SHpU0UdIlwHvA5AJtNwHNbpvIXrUJKJdfP/QATwMvmNmAbxoeV1WMHx0F3gBeMbPOUjmRJNCDnqnmkA4D+4Ajbtu4wsP2JPAq8BHwte+MTEVJFUckvVlAgeKEpM2SnpF0y8iwSJJJes6j4LG43FgkuYfWA98Cw/PwXpehfAZ8Duw0s9NjXNQEFxqdO8b3HTezSZ7AKoCrgSbgGncov25mrUntoYkWmCXNBFYw2Kr4Htjm+yCCu+h/gPPG+Gg/MM3M/hplLHM3uhFYBCwApuQomjSa2dayLzBH9Gelx5L/2HUDhmxnuEL0akmbXPG6EG0ouyUfp0knaRZwm0tfb/Y073UH2lRgQkQXjpnZlLJb8hFANgGr3HIstSqSiKVLEoe6uuk64C6P0OqEZ9rpOyGUyTaya3Hs8IC5Fqg1s3rgJvyfIilEXeWYyxc6Mzd75P2/A08M5eNmthV4OwXXfs4cUBfCvO+ZCXXmiFs3puDeD1mcoQ/iXzPN1alsBboT9u3TTAGVVA08GcG01j2xPPzw6AHeStC9Qy6Ty9QMvTFi4aQizxbRAvQl5NvzZvZf1oDOi2F7XY4QZy+wJgG/dgEvJx3MFkOzU7gZa2LufV0MVvT7sgg0zpJqyBOIDwB3RDz1/wCazOyXNNKtYuhADNs6SRflgXoKWAa85DHel8C1ZtaexoUWC+iWmPaNo6SMA2b2iKsHtI0yxm7gHmCBmR1MLYUt0gO3FcB+YGbE4deb2QMFhmiz3L57mZswncBXZra7ANtsAHXO3gesjzj8PjObnfYyyhrQCgbbIQ0Rv2KWmXWUO9CipZ4uJ1/BYCkuiprIgIpabTKz34AlDPbQfTUnAM0NtR24HthZxFi2eCpVk05SpaT7Je0toIl2XFJ9FliUvEnn6qRzOdMrrwOGfqZ9xAXiLWa2/6w65YNKtIcGoEEBaAAagAYFoAFoABoUgAagAWgAGhSABqABaFAAGoCOD/0PBUMMq8imKnUAAAAASUVORK5CYII=",
      name: "icon_Fan_filled_V01.png",
      sidecarId: "c45ceebfd0bafbec826366307f2886bf",
      pixelFormat: "RGBA8888",
      width: 84, height: 84
    })
  });
  function renderFanButton(title,subtitle,filled,selected){const a=filled?assets.fanFilled:assets.fan;return '<button type="button" class="oem-dtb oem-dtb-bitmap-row '+(selected?"is-selected":"")+'" aria-pressed="'+Boolean(selected)+'"><span class="oem-dtb-icon oem-dtb-bitmap"><img src="'+a.src+'" alt="" data-resource="'+(filled?"icon_Fan_filled":"icon_Fan")+'" width="84" height="84"></span><span class="oem-dtb-copy"><strong>'+title+'</strong><small>'+subtitle+'</small></span></button>';}
  function renderFanStateSamples(){
    return '<div class="oem-bitmap-samples">'+
      '<div class="oem-bitmap-state"><div class="oem-bitmap-frame"><img src="'+assets.fan.src+'" alt="BMW ID8 Fan default bitmap"></div><div><strong>Fan · default</strong><small>icon_Fan · ARGB1555 · 84 × 84</small></div></div>'+
      '<div class="oem-bitmap-state"><div class="oem-bitmap-frame"><img src="'+assets.fanFilled.src+'" alt="BMW ID8 Fan filled bitmap"></div><div><strong>Fan · filled</strong><small>icon_Fan_filled · RGBA8888 · 84 × 84</small></div></div>'+
    '</div>';
  }
  root.MGU22OEMIcons = Object.freeze({assets,renderFanStateSamples,renderFanButton});
})(typeof globalThis!=="undefined"?globalThis:this);
