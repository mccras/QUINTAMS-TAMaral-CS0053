# QUINTAMS TAMaral executed test cases

The inputs and exact expected values are defined in each linked executable test method. This matrix records the actual outcome from the saved automated run; `automated-tests.json` and `junit.xml` retain the full case IDs and timings.

Recorded run: 2026-11-26T00:31:25.679289+00:00 UTC.

| ID | Area and procedure source | Expected behavior | Actual result |
| --- | --- | --- | --- |
| TC-01 | Unit: [test_complete_and_empty_totals](../tests/test_domain.py) | Complete and empty totals | Passed (0.0002s) |
| TC-02 | Unit: [test_impossible_counts_rejected](../tests/test_domain.py) | Impossible counts rejected | Passed (0.0004s) |
| TC-03 | Unit: [test_percentage_is_rounded_to_one_decimal](../tests/test_domain.py) | Percentage is rounded to one decimal | Passed (0.0001s) |
| TC-04 | Unit: [test_zero_assigned_tasks_returns_zero](../tests/test_domain.py) | Zero assigned tasks returns zero | Passed (0.0000s) |
| TC-05 | Unit: [test_at_exact_deadline_is_submitted_on_time](../tests/test_domain.py) | At exact deadline is submitted on time | Passed (0.0001s) |
| TC-06 | Unit: [test_clock_returns_aware_utc](../tests/test_domain.py) | Clock returns aware utc | Passed (0.0001s) |
| TC-07 | Unit: [test_one_second_after_deadline_is_late](../tests/test_domain.py) | One second after deadline is late | Passed (0.0001s) |
| TC-08 | Unit: [test_parser_normalizes_to_utc](../tests/test_domain.py) | Parser normalizes to utc | Passed (0.0001s) |
| TC-09 | Unit: [test_parser_rejects_naive_dates_and_invalid_values](../tests/test_domain.py) | Parser rejects naive dates and invalid values | Passed (0.0002s) |
| TC-10 | Unit: [test_timezone_equivalent_submission_is_on_time](../tests/test_domain.py) | Timezone equivalent submission is on time | Passed (0.0001s) |
| TC-11 | Unit: [test_unsubmitted_after_deadline_is_overdue](../tests/test_domain.py) | Unsubmitted after deadline is overdue | Passed (0.0001s) |
| TC-12 | Unit: [test_unsubmitted_at_exact_deadline_is_pending](../tests/test_domain.py) | Unsubmitted at exact deadline is pending | Passed (0.0001s) |
| TC-13 | Unit: [test_empty_required_fields_are_rejected](../tests/test_domain.py) | Empty required fields are rejected | Passed (0.0003s) |
| TC-14 | Unit: [test_identifier_punctuation_rejected](../tests/test_domain.py) | Identifier punctuation rejected | Passed (0.0003s) |
| TC-15 | Unit: [test_invalid_email_rejected](../tests/test_domain.py) | Invalid email rejected | Passed (0.0004s) |
| TC-16 | Unit: [test_non_string_or_oversized_name_rejected](../tests/test_domain.py) | Non string or oversized name rejected | Passed (0.0003s) |
| TC-17 | Unit: [test_normalizes_identifier_and_whitespace](../tests/test_domain.py) | Normalizes identifier and whitespace | Passed (0.0001s) |
| TC-18 | Unit: [test_optional_email_can_be_empty](../tests/test_domain.py) | Optional email can be empty | Passed (0.0001s) |
| TC-19 | Unit: [test_payload_must_be_object](../tests/test_domain.py) | Payload must be object | Passed (0.0002s) |
| TC-20 | Unit: [test_rejects_duplicate_or_nonpositive_student_ids](../tests/test_domain.py) | Rejects duplicate or nonpositive student ids | Passed (0.0012s) |
| TC-21 | Unit: [test_rejects_invalid_priority_and_title](../tests/test_domain.py) | Rejects invalid priority and title | Passed (0.0002s) |
| TC-22 | Unit: [test_rejects_oversized_description](../tests/test_domain.py) | Rejects oversized description | Passed (0.0001s) |
| TC-23 | Unit: [test_requires_subject_and_deadline](../tests/test_domain.py) | Requires subject and deadline | Passed (0.0002s) |
| TC-24 | Unit: [test_task_has_normalized_values_and_defaults](../tests/test_domain.py) | Task has normalized values and defaults | Passed (0.0001s) |
| TC-25 | HTTP black box: [test_complete_student_task_submission_crud_lifecycle](../tests/test_http.py) | Complete student task submission crud lifecycle | Passed (0.6311s) |
| TC-26 | HTTP black box: [test_cross_origin_create_and_delete_are_forbidden](../tests/test_http.py) | Cross origin create and delete are forbidden | Passed (0.1486s) |
| TC-27 | HTTP black box: [test_duplicate_id_returns_409_with_error_envelope](../tests/test_http.py) | Duplicate id returns 409 with error envelope | Passed (0.2338s) |
| TC-28 | HTTP black box: [test_future_submission_is_rejected_and_reset_restores_pending](../tests/test_http.py) | Future submission is rejected and reset restores pending | Passed (0.2000s) |
| TC-29 | HTTP black box: [test_health_success_envelope_and_security_headers](../tests/test_http.py) | Health success envelope and security headers | Passed (0.1217s) |
| TC-30 | HTTP black box: [test_invalid_json_and_non_finite_numbers_return_400](../tests/test_http.py) | Invalid json and non finite numbers return 400 | Passed (0.1567s) |
| TC-31 | HTTP black box: [test_missing_required_fields_and_boolean_ids_return_400](../tests/test_http.py) | Missing required fields and boolean ids return 400 | Passed (0.1564s) |
| TC-32 | HTTP black box: [test_missing_resources_and_unsupported_methods_have_correct_status](../tests/test_http.py) | Missing resources and unsupported methods have correct status | Passed (0.3132s) |
| TC-33 | HTTP black box: [test_non_object_payloads_return_400](../tests/test_http.py) | Non object payloads return 400 | Passed (0.1836s) |
| TC-34 | HTTP black box: [test_oversized_json_is_rejected_before_body_is_read](../tests/test_http.py) | Oversized json is rejected before body is read | Passed (0.1560s) |
| TC-35 | HTTP black box: [test_oversized_search_is_bad_request_and_sql_query_is_harmless](../tests/test_http.py) | Oversized search is bad request and sql query is harmless | Passed (0.2289s) |
| TC-36 | HTTP black box: [test_same_origin_browser_write_is_allowed](../tests/test_http.py) | Same origin browser write is allowed | Passed (0.1711s) |
| TC-37 | HTTP black box: [test_static_index_is_served_and_head_has_no_body](../tests/test_http.py) | Static index is served and head has no body | Passed (0.5505s) |
| TC-38 | HTTP black box: [test_traversal_database_and_source_files_are_never_served](../tests/test_http.py) | Traversal database and source files are never served | Passed (0.1582s) |
| TC-39 | HTTP black box: [test_unassigned_submission_returns_404_without_creating_record](../tests/test_http.py) | Unassigned submission returns 404 without creating record | Passed (0.2027s) |
| TC-40 | HTTP black box: [test_wrong_content_type_and_missing_body_are_rejected](../tests/test_http.py) | Wrong content type and missing body are rejected | Passed (0.1410s) |
| TC-41 | Database integration: [test_case_insensitive_duplicate_student_id_is_conflict_without_extra_record](../tests/test_service.py) | Case insensitive duplicate student id is conflict without extra record | Passed (0.1151s) |
| TC-42 | Database integration: [test_dashboard_counts_late_as_completed_and_overdue_as_pending](../tests/test_service.py) | Dashboard counts late as completed and overdue as pending | Passed (0.2277s) |
| TC-43 | Database integration: [test_database_enforces_unique_assignment_pair](../tests/test_service.py) | Database enforces unique assignment pair | Passed (0.1211s) |
| TC-44 | Database integration: [test_database_failure_rolls_back_complete_student_deletion](../tests/test_service.py) | Database failure rolls back complete student deletion | Passed (0.1569s) |
| TC-45 | Database integration: [test_duplicate_on_student_update_rolls_back_original_fields](../tests/test_service.py) | Duplicate on student update rolls back original fields | Passed (0.2280s) |
| TC-46 | Database integration: [test_empty_dashboard_has_zero_counts_and_zero_progress](../tests/test_service.py) | Empty dashboard has zero counts and zero progress | Passed (0.1680s) |
| TC-47 | Database integration: [test_future_submission_and_missing_timestamp_are_rejected_without_mutation](../tests/test_service.py) | Future submission and missing timestamp are rejected without mutation | Passed (0.1262s) |
| TC-48 | Database integration: [test_invalid_student_input_does_not_write_to_database](../tests/test_service.py) | Invalid student input does not write to database | Passed (0.0811s) |
| TC-49 | Database integration: [test_invalid_task_assignment_update_preserves_existing_task_and_submission](../tests/test_service.py) | Invalid task assignment update preserves existing task and submission | Passed (0.1519s) |
| TC-50 | Database integration: [test_missing_student_read_update_and_delete_return_not_found](../tests/test_service.py) | Missing student read update and delete return not found | Passed (0.0933s) |
| TC-51 | Database integration: [test_new_service_instance_reads_persisted_records](../tests/test_service.py) | New service instance reads persisted records | Passed (0.1753s) |
| TC-52 | Database integration: [test_nonexistent_task_assignee_does_not_create_partial_task](../tests/test_service.py) | Nonexistent task assignee does not create partial task | Passed (0.1031s) |
| TC-53 | Database integration: [test_student_create_read_update_delete_normalizes_and_persists](../tests/test_service.py) | Student create read update delete normalizes and persists | Passed (0.3585s) |
| TC-54 | Database integration: [test_student_deletion_cascades_and_preserves_other_students](../tests/test_service.py) | Student deletion cascades and preserves other students | Passed (0.2302s) |
| TC-55 | Database integration: [test_student_search_is_case_insensitive_and_sql_injection_is_literal](../tests/test_service.py) | Student search is case insensitive and sql injection is literal | Passed (0.1984s) |
| TC-56 | Database integration: [test_submission_requires_existing_assignment](../tests/test_service.py) | Submission requires existing assignment | Passed (0.1677s) |
| TC-57 | Database integration: [test_submission_upsert_late_transition_and_reset_use_one_assignment](../tests/test_service.py) | Submission upsert late transition and reset use one assignment | Passed (0.1237s) |
| TC-58 | Database integration: [test_task_create_assigns_students_and_reports_zero_initial_completion](../tests/test_service.py) | Task create assigns students and reports zero initial completion | Passed (0.1506s) |
| TC-59 | Database integration: [test_task_delete_cascades_assignments_and_submissions_but_keeps_students](../tests/test_service.py) | Task delete cascades assignments and submissions but keeps students | Passed (0.3100s) |
| TC-60 | Database integration: [test_task_search_treats_sql_and_wildcard_characters_as_text](../tests/test_service.py) | Task search treats sql and wildcard characters as text | Passed (0.1657s) |
| TC-61 | Database integration: [test_task_update_keeps_retained_submission_and_removes_unassigned_submission](../tests/test_service.py) | Task update keeps retained submission and removes unassigned submission | Passed (0.3213s) |
