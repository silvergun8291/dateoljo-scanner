function show() {
    fetch('http://127.0.0.1:5000/api/results?is_vulnerable=true')
        .then(response => response.json())
        .then(data => {
            if (data.results_by_plugin && Array.isArray(data.results_by_plugin)) {
                const pluginData = data.results_by_plugin;

                for (const pluginInfo of pluginData) {
                    const plugin = Object.keys(pluginInfo)[0];
                    const pluginItems = pluginInfo[plugin];
                    const date = new Date(pluginItems[0].created_at).toISOString().split('T')[0];

                    console.log('Plugin: ' + plugin);
                    console.log('Date: ' + date);

                    for (const item of pluginItems) {
                        const functionName = item.function;
                        const isVulnerable = item.is_vulnerable;
                        const vulnerability = item.vulnerability;
                        const impact = item.impact;

                        console.log('Function: ' + functionName);
                        console.log('Is Vulnerable: ' + isVulnerable);
                        console.log('Vulnerability: ' + vulnerability);
                        console.log('Impact: ' + impact);
                    }
                }
            } else {
                console.log('results_by_plugin is not iterable');
            }
        });
}