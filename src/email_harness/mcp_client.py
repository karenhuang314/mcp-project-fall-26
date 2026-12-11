"""Week 3: connect the agent to MCP tools (TODO 8 and optional TODO 9)."""

from .helpers import async_helpers


def list_tools(server_url):
    """Return the MCP server's tools as dictionaries."""
    result = async_helpers.run_async(
        async_helpers.async_list_tools(server_url)
    )
    tools = []

    # Keep only the fields needed to describe each tool to Gemini.
    for tool in result.tools:
        tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema or {
                    "type": "object",
                    "properties": {},
                },
            }
        )

    return tools


def call_tool(server_url, tool_name, arguments):
    """Call one MCP tool and return its structured result or an error."""
    result = async_helpers.run_async(
        async_helpers.async_call_tool(server_url, tool_name, arguments)
    )

    text_parts = []
    for block in result.content or []:
        text = getattr(block, "text", None)
        if text:
            text_parts.append(text)
    joined_text = "\n".join(text_parts)

    if result.is_error:
        if joined_text:
            return {"error": joined_text}
        return {"error": f"Tool '{tool_name}' failed."}

    if result.structured_content is not None:
        return result.structured_content

    return {"result": joined_text}


def read_resource(server_url, resource_uri):
    """Read a text resource from an MCP server."""
    result = async_helpers.run_async(
        async_helpers.async_read_resource(server_url, resource_uri)
    )

    text_parts = []
    for block in result.contents or []:
        text = getattr(block, "text", None)
        if text:
            text_parts.append(text)

    if not text_parts:
        raise ValueError(f"Resource '{resource_uri}' did not return text.")

    return "\n".join(text_parts)


def get_prompt(server_url, prompt_name, arguments=None):
    """Get a prompt from an MCP server and join its text messages."""
    prompt_args = {} if arguments is None else arguments
    result = async_helpers.run_async(
        async_helpers.async_get_prompt(server_url, prompt_name, prompt_args)
    )

    message_parts = []
    for message in result.messages or []:
        content = getattr(message, "content", None)
        text = getattr(content, "text", None)
        if text:
            message_parts.append(text)

    if not message_parts:
        raise ValueError(f"Prompt '{prompt_name}' did not return text.")

    return "\n\n".join(message_parts)