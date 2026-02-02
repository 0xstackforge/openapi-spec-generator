import json
import glob
import os


def load_flow_data(flow_path='flows/*.json'):
    """
    Load and parse flow data from JSON files in a directory.

    Args:
        flow_path (str): Path pattern to scan for flow JSON files

    Returns:
        list: List of dictionaries containing prompt, body, and label for each file
    """
    flows = []

    try:
        # Scan for all matching JSON files
        for file_path in glob.glob(flow_path):
            try:
                with open(file_path) as f:
                    prompt, body = f.read().split("-----")
                    body = json.loads(body)
                    label = f"{body['flow']['projectName']} - {body['flow']['serviceName']} - {body['flow']['type']}"
                    flows.append({"prompt": prompt, "body": body, "label": label})
            except Exception as e:
                print(f"Error loading flow file {file_path}: {str(e)}")
                continue

        return flows

    except Exception as e:
        print(f"Error scanning for flow files: {str(e)}")
        return []


# Example usage
flows = load_flow_data()
for flow in flows:
    print(json.dumps(flow["body"], indent=2))
    print(flow["label"])
    print("---")
