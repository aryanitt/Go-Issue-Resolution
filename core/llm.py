import os
import json
import time
from typing import Type, Optional, List, Dict, Any
from pydantic import BaseModel

class LLMResponse(BaseModel):
    text: str
    usage: Dict[str, int] = {"prompt_tokens": 0, "completion_tokens": 0}

class LLMClient:
    def __init__(self, provider: str = "mock", model: Optional[str] = None, api_key: Optional[str] = None):
        self.provider = provider.lower()
        self.model = model
        self.api_key = api_key or self._get_default_key()

    def _get_default_key(self) -> Optional[str]:
        if self.provider == "openai":
            return os.getenv("OPENAI_API_KEY")
        elif self.provider == "anthropic":
            return os.getenv("ANTHROPIC_API_KEY")
        elif self.provider == "gemini":
            return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        return None

    def generate(self, system_prompt: Optional[str], prompt: str, temperature: float = 0.2) -> str:
        if self.provider == "mock":
            return self._mock_generate(system_prompt, prompt)
        
        # Real LLM API logic (OpenAI, Anthropic, Gemini)
        if self.provider == "openai":
            return self._generate_openai(system_prompt, prompt, temperature)
        elif self.provider == "anthropic":
            return self._generate_anthropic(system_prompt, prompt, temperature)
        elif self.provider == "gemini":
            return self._generate_gemini(system_prompt, prompt, temperature)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    def _generate_openai(self, system_prompt: Optional[str], prompt: str, temperature: float) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.model or "gpt-4o",
                messages=messages,
                temperature=temperature
            )
            return response.choices[0].message.content
        except ImportError:
            return "[Error: openai client library not installed. Fallback to mock behavior.]"
        except Exception as e:
            return f"[OpenAI Error: {str(e)}]"

    def _generate_anthropic(self, system_prompt: Optional[str], prompt: str, temperature: float) -> str:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)
            
            kwargs = {
                "model": self.model or "claude-3-5-sonnet-20241022",
                "max_tokens": 4000,
                "temperature": temperature,
                "messages": [{"role": "user", "content": prompt}]
            }
            if system_prompt:
                kwargs["system"] = system_prompt
                
            response = client.messages.create(**kwargs)
            return response.content[0].text
        except ImportError:
            return "[Error: anthropic client library not installed. Fallback to mock behavior.]"
        except Exception as e:
            return f"[Anthropic Error: {str(e)}]"

    def _generate_gemini(self, system_prompt: Optional[str], prompt: str, temperature: float) -> str:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=self.api_key)
            
            config = types.GenerateContentConfig(
                temperature=temperature,
            )
            if system_prompt:
                config.system_instruction = system_prompt
                
            response = client.models.generate_content(
                model=self.model or "gemini-2.5-flash",
                contents=prompt,
                config=config
            )
            return response.text
        except ImportError:
            return "[Error: google-genai client library not installed. Fallback to mock behavior.]"
        except Exception as e:
            return f"[Gemini Error: {str(e)}]"

    def _mock_generate(self, system_prompt: Optional[str], prompt: str) -> str:
        prompt_lower = prompt.lower()
        system_lower = system_prompt.lower() if system_prompt else ""
        is_cobra = "cobra" in prompt_lower or "cobra" in system_lower
        
        # 1. Planner Agent context
        if "planner" in system_lower:
            if is_cobra:
                return """# Issue Analysis

Problem:
Cobra commands do not provide an API to intercept and customize how flag parsing and validation errors are formatted. By default, flag errors output standard library styling, which might not align with custom user application styling or error structure.

Expected Result:
Add a formatter callback mechanism `SetFlagErrorFunc` on the Command struct to allow users to register a custom flag formatting callback function.

Potential Components:
- `command.go`
- `command_test.go`
"""
            return """# Issue Analysis

Problem:
The current recovery middleware in `gin-gonic/gin` ignores custom writer options when generating error headers and logs. When a custom `RecoveryWithWriter` is initialized with configuration options, the system defaults to writing directly to `gin.DefaultWriter` instead of using the caller's specified standard logger or custom stream under specific conditions (e.g. during recovery execution failure).

Expected Result:
The Recovery middleware should strictly respect the custom io.Writer provided to it, both during the default log stream configuration and inside any nested panics/aborted recovery contexts.

Potential Components:
- `recovery.go`
- `recovery_test.go`
"""

        # 2. Explorer Agent context
        elif "explorer" in system_lower:
            if is_cobra:
                return """# Repository Findings

Relevant Files:
- [command.go](file:///mock/spf13/cobra/command.go)
- [command_test.go](file:///mock/spf13/cobra/command_test.go)

Reason:
`command.go` defines command execution and flag parsing loops. `command_test.go` is where we can add verification test cases for flag error formatter callback functions.
"""
            return """# Repository Findings

Relevant Files:
- [recovery.go](file:///mock/gin-gonic/gin/recovery.go)
- [recovery_test.go](file:///mock/gin-gonic/gin/recovery_test.go)

Reason:
`recovery.go` defines `RecoveryWithWriter` and its core handlers. `recovery_test.go` contains the validation tests that check how log output is routed during recovery. We must ensure the recovery handler uses the writer configured in the middleware struct instead of hardcoded fallbacks.
"""

        # 3. Coder Agent context
        elif "coder" in system_lower:
            if is_cobra:
                return """# Code Changes

We will modify `command.go` to add the `flagErrorFunc` field, `SetFlagErrorFunc` method, and invoke it during command flag parsing:

```diff
--- command.go
+++ command.go
@@ -28,6 +28,8 @@
 	// SilenceErrors is an option to quiet errors.
 	SilenceErrors bool
 
+	flagErrorFunc func(*Command, error) error
+
 	// SilenceUsage is an option to quiet usage messages.
 	SilenceUsage bool
 }
@@ -115,6 +117,10 @@
 	c.flagErrorBuf = s
 }
 
+func (c *Command) SetFlagErrorFunc(f func(*Command, error) error) {
+	c.flagErrorFunc = f
+}
+
 func (c *Command) ParseFlags(args []string) error {
 	if err := c.Flags().Parse(args); err != nil {
+		if c.flagErrorFunc != nil {
+			err = c.flagErrorFunc(c, err)
+		}
 		return err
 	}
 	return nil
 }
```
"""
            return """# Code Changes

We will modify `recovery.go` to use the request-specific recovery handler configured with the custom writer.

```diff
--- recovery.go
+++ recovery.go
@@ -49,6 +49,9 @@
 func RecoveryWithWriter(out io.Writer, recovery ...RecoveryFunc) HandlerFunc {
 	if len(recovery) > 0 {
 		return RecoveryWithWriterAndFunc(out, recovery[0])
 	}
-	return RecoveryWithWriterAndFunc(gin.DefaultWriter, defaultRecovery)
+	return RecoveryWithWriterAndFunc(out, defaultRecovery)
 }
```
"""

        # 4. Tester Agent context
        elif "tester" in system_lower or "test agent" in system_lower:
            if is_cobra:
                return """# Tests Added/Updated

Added `TestSetFlagErrorFunc` in `command_test.go` to verify error formatting behaves correctly:

```go
func TestSetFlagErrorFunc(t *testing.T) {
	c := &Command{Use: "test"}
	c.Flags().String("name", "", "name value")
	c.SetFlagErrorFunc(func(cmd *Command, err error) error {
		return fmt.Errorf("custom prefix: %w", err)
	})
	err := c.ParseFlags([]string{"--invalid-flag"})
	if err == nil || !strings.HasPrefix(err.Error(), "custom prefix:") {
		t.Fatalf("expected custom prefix error, got: %v", err)
	}
}
```
"""
            return """# Tests Added/Updated

Added `TestRecoveryWithCustomWriter` in `recovery_test.go` to verify recovery output goes to custom buffer:

```go
func TestRecoveryWithCustomWriter(t *testing.T) {
	buffer := new(bytes.Buffer)
	router := New()
	router.Use(RecoveryWithWriter(buffer))
	router.GET("/recovery", func(c *Context) {
		panic("OOM Error")
	})
	// Run request and assert buffer contains "OOM Error"
}
```
"""

        # 5. Reviewer Agent context
        elif "reviewer" in system_lower:
            if is_cobra:
                return """# Code Review Summary
**Status:** Approved
**Review comments:** Adding `SetFlagErrorFunc` allows users to cleanly customize standard error strings. Concurrency safety is preserved since it is initialized during configuration. Tests successfully verify flag formatting custom logic.
"""
            return """# Code Review Summary
**Status:** Approved
**Review comments:** The code changes to `recovery.go` cleanly forward the custom writer to `RecoveryWithWriterAndFunc` instead of falling back to `gin.DefaultWriter`. The unit tests are correctly structured and verify this logic.
"""

        # 6. PR Summary Generator
        elif "pr" in system_lower:
            if is_cobra:
                return """# PR Title
feat: add SetFlagErrorFunc to allow command flag error customization

# PR Body
### Summary
This PR introduces the `SetFlagErrorFunc` callback to `cobra.Command`. It allows users to register a custom error handler or formatter callback for flag parsing failures, rather than relying on default outputs.

### Changes
- Added `flagErrorFunc` field and `SetFlagErrorFunc` setter to `Command` struct.
- Updated `ParseFlags` in `command.go` to pipe errors through the formatter if defined.
- Added comprehensive unit tests in `command_test.go`.

### Testing
- Executed `go test -v -run TestSetFlagErrorFunc` (Success)
"""
            return """# PR Title
fix(recovery): enforce custom writer configuration in RecoveryWithWriter

# PR Body
### Summary
This PR fixes an issue where the Recovery middleware ignored the custom `io.Writer` in `RecoveryWithWriter` if no custom recovery function was explicitly provided, falling back erroneously to `gin.DefaultWriter`.

### Changes
- Updated `RecoveryWithWriter` in `recovery.go` to forward the custom `io.Writer` interface instead of using `gin.DefaultWriter` as a fallback.
- Added `TestRecoveryWithCustomWriter` in `recovery_test.go` to verify correct log output routing.

### Testing
- Executed `go test -v -run TestRecoveryWithCustomWriter` (Success)
"""
        
        # Generic response fallback
        return f"[Mock Response for prompt: {prompt[:50]}...]"
