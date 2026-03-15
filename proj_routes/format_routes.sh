#!/usr/bin/env bash

## Set the value for the repo name "NEWREPOVAL" then source the call_format_routes_script

PROJLAKEDIR=$(python3 -c "
import os
repo = os.path.dirname(os.getcwd())
print(os.path.abspath(repo))
")

NEWREPOVAL=$(python3 -c "
import os
print(os.path.basename(os.getcwd()))
")

export ROUTESPATH="${PROJLAKEDIR}/${NEWREPOVAL}/proj_routes/routes.sh"
export ROUTESDIR="${PROJLAKEDIR}/${NEWREPOVAL}/proj_routes"
export ROUTESFILENAME="routes.py"

format_routes_script() {
    local original_file="$1"
    local sendto="$2"
    local filename="$3"
    local app_repo_lake="$4"  # e.g., "APPPROJDIR_OPTPROJLAKEDIR=my_repo_override"
    local override_kv="$5"    # e.g., "REPOVAL=APPPROJDIR_OPTPROJLAKEDIR"

    if [[ ! -f "$original_file" ]]; then
        echo "File not found: $original_file"
        return 1
    fi

    if [[ ! -r "$original_file" ]]; then
        echo "File is not readable: $original_file"
        return 1
    fi

    mkdir -p "$sendto"
    local modified_file="${sendto}/${filename}"
    local abs_script_path
    abs_script_path=$(realpath "$original_file")

    echo "Stripping 'export', converting to Python syntax, applying overrides, and writing to: $modified_file"

    # Parse override #1
    local projdir_override_var=""
    local projdir_override_value=""
    if [[ -n "$app_repo_lake" ]]; then
        projdir_override_var="${app_repo_lake%%=*}"
        projdir_override_value="${app_repo_lake#*=}"
    fi

    # Parse override #2
    local override_var=""
    local override_value=""
    if [[ -n "$override_kv" ]]; then
        override_var="${override_kv%%=*}"
        override_value="${override_kv#*=}"
    fi


    {
        echo "# Auto-generated from Bash script"
        echo "## This python module was created by bash script ${abs_script_path} ###"
        echo "# Do not edit manually"
        echo
    } > "$modified_file"

    while IFS= read -r line || [[ -n "$line" ]]; do
        if [[ "$line" =~ ^[[:space:]]*#.*$ || "$line" =~ ^[[:space:]]*$ ]]; then
            echo "$line" >> "$modified_file"
            continue
        fi

        # Strip 'export' and leading spaces
        stripped_line="$(echo "$line" | sed -E 's/^[[:space:]]*export[[:space:]]+//')"

        varname="${stripped_line%%=*}"
        raw_value="${stripped_line#*=}"

        # Determine final value to use
        if [[ "$varname" == "$projdir_override_var" && -n "$projdir_override_value" ]]; then
            python_value="$projdir_override_value"
        elif [[ "$varname" == "$override_var" && -n "$override_value" ]]; then
            python_value="$override_value"
        else
            # Remove surrounding quotes
            raw_value="${raw_value%\"}"
            raw_value="${raw_value#\"}"

            # Replace ${VAR} → {VAR}
            python_value="$(echo "$raw_value" | sed -E 's/\$\{([A-Za-z_][A-Za-z0-9_]*)\}/\{\1\}/g')"
        fi

        # Output final Python assignment (no spaces)
        echo "${varname}=f\"${python_value}\"" >> "$modified_file"

    done < "$original_file"
}

call_format_routes_script() {
    format_routes_script "${ROUTESPATH}" "${ROUTESDIR}" "${ROUTESFILENAME}" "APPPROJDIR_OPTPROJLAKEDIR=${PROJLAKEDIR}" "REPOVAL=${NEWREPOVAL}"
    echo "Routes reformatted."
}