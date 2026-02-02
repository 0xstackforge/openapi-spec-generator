<script lang="ts">
    import { onMount } from 'svelte';
    import { browser } from '$app/environment';

    // Extend the Window interface to include require and monaco
    declare global {
        interface Window {
            require?: any;
            monaco?: any;
        }
    }

    // Props for the component
    export let code: string = '';
    export let language: string = 'json'; // Default to json
    const monokaiTheme = {
        base: 'vs-dark', // or 'vs' for a light theme
        inherit: true,
        rules: [
            { token: 'comment', foreground: '6A9955' },
            { token: 'string', foreground: 'CE9178' },
            { token: 'keyword', foreground: 'D4D4D4', fontStyle: 'bold' },
            { token: 'number', foreground: 'B5CEA8' },
            { token: 'operator', foreground: 'D4D4D4' },
            { token: 'identifier', foreground: 'D4D4D4' },
            { token: 'type.identifier', foreground: 'D4D4D4' },
            { token: 'namespace.identifier', foreground: 'D4D4D4' },
            { token: 'predefined.identifier', foreground: 'D4D4D4' },
            { token: 'constant.numeric', foreground: 'B5CEA8' },
            { token: 'constant.language', foreground: '569CD6' },
            { token: 'constant.character', foreground: 'CE9178' },
            { token: 'constant.other', foreground: 'D4D4D4' },
            { token: 'variable', foreground: '9CDCFE' },
            { token: 'variable.parameter', foreground: '9CDCFE' },
            { token: 'storage.modifier', foreground: 'D4D4D4' },
            { token: 'storage.type', foreground: '569CD6', fontStyle: 'bold' },
            { token: 'entity.name.type', foreground: '569CD6' },
            { token: 'entity.name.tag', foreground: '569CD6', fontStyle: 'bold' },
            { token: 'entity.other.inherited-class', foreground: '569CD6' },
            { token: 'entity.name.class', foreground: '569CD6' },
            { token: 'entity.name.function', foreground: 'DCDCAA' },
            { token: 'entity.other.attribute-name', foreground: '9CDCFE' },
            { token: 'constant.other.color', foreground: 'CE9178' },
            { token: 'punctuation.definition.string.begin.js', foreground: 'CE9178' },
            { token: 'punctuation.definition.string.end.js', foreground: 'CE9178' },
            { token: 'punctuation.definition.string.begin.ts', foreground: 'CE9178' },
            { token: 'punctuation.definition.string.end.ts', foreground: 'CE9178' },
            { token: 'string.quoted.single.js', foreground: 'CE9178' },
            { token: 'string.quoted.double.js', foreground: 'CE9178' },
            { token: 'string.quoted.single.ts', foreground: 'CE9178' },
            { token: 'string.quoted.double.ts', foreground: 'CE9178' },
        ],
        colors: {
            'editor.background': '#000000',
            'editor.foreground': '#D4D4D4',
            'editor.lineHighlightBackground': '#2A2D2E',
            'editorCursor.foreground': '#569CD6',
            'editorWhitespace.foreground': '#404040',
            'editorIndentGuide.background': '#404040',
            'editorTokenColor.foreground': '#D4D4D4',
        },
    };

    // DOM element to render the Monaco Editor
    let container: HTMLDivElement;

    // Monaco Editor instance
    let editor: any;

    function loadMonaco(): Promise<void> {
        return new Promise((resolve, reject) => {
            if (window.require) {
                resolve();
                return;
            }

            const loaderScript = document.createElement('script');
            loaderScript.src = 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.52.0/min/vs/loader.js';
            loaderScript.onload = () => {
                resolve();
            };
            loaderScript.onerror = (err) => {
                reject(new Error('Failed to load Monaco Editor loader: ' + err));
            };
            document.head.appendChild(loaderScript);
        });
    }

    function configureMonaco(): Promise<void> {
        return new Promise((resolve, reject) => {
            if (!window.require) {
                reject(new Error('Monaco Editor loader not found'));
                return;
            }

            window.require.config({
                paths: {
                    vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.52.0/min/vs',
                },
            });

            window.require(
                ['vs/editor/editor.main'],
                () => {
                    window.dispatchEvent(new CustomEvent('monacoLoaded'));
                    resolve();
                },
                (err: any) => {
                    reject(new Error('Failed to load Monaco Editor: ' + err));
                }
            );
        });
    }

    function initEditor() {
        window.monaco.editor.defineTheme('monokai', monokaiTheme);

        const editorConfig = {
            value: code,
            language: language,
            theme: 'monokai',
            automaticLayout: true,
        };

        editor = window.monaco.editor.create(container, editorConfig);

        editor.onDidChangeModelContent(() => {
            console.log('Editor content changed:', editor.getValue());
        });
    }
    onMount(async () => {


        try {
            await loadMonaco();
            await configureMonaco();

            // Wait for Monaco Editor to be loaded
            if (window.monaco) {
                initEditor();
            } else {
                window.addEventListener('monacoLoaded', initEditor);
            }
        } catch (error) {
            console.error('Error loading Monaco Editor:', error);
        }
    });
</script>

<svelte:head>
    <!-- Optionally, you can include the loader script here, but it's handled in the script -->
</svelte:head>

<!-- Container for the Monaco Editor -->
<div class="editor-container h-full" bind:this={container}></div>

<style>
    /* Add basic styling to the container if needed */
    .editor-container {
        height: 100%;
        width: 100%;
    }
</style>
