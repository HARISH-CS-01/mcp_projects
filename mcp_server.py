from mcp.server.fastmcp import FastMCP
mcp=FastMCP("mcp_server_first")

@mcp.tool(description="Calculate the salary based on the experience and position")
def get_salary(experience:int,position:str)->int:
    """Calculate the salary based on the experience and position"""
    if position=="developer":
        return experience*1000
    elif position=="manager":
        return experience*2000
    else:
        return experience*500



if __name__=="__main__":
    mcp.run(transport="stdio")