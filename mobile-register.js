if ('serviceWorker' in navigator && window.isSecureContext) navigator.serviceWorker.register('/theatre/mobile-sw.js', {scope:'/theatre/',updateViaCache:'none'}).catch(()=>{});
