-- Explicit administrator deletion, including dependent analytical facts.
DELIMITER $$
CREATE PROCEDURE sp_delete_run(IN p_run INT, IN p_actor INT)
BEGIN
 DECLARE v_lock INT;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION
 BEGIN SET @campus_delete_run=NULL; RESIGNAL; END;
 SELECT lock_id INTO v_lock FROM scheduling_lock WHERE lock_id=1 FOR UPDATE;
 IF NOT EXISTS(SELECT 1 FROM users WHERE user_id=p_actor AND role='ADMIN' AND is_active=1) THEN
 SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='An active administrator is required to delete a timetable.'; END IF;
 IF NOT EXISTS(SELECT 1 FROM timetable_runs WHERE run_id=p_run) THEN
 SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Timetable does not exist.'; END IF;
 SET @campus_delete_run=p_run;
 DELETE FROM dw_teaching_fact WHERE run_id=p_run;
 DELETE FROM approval_history WHERE run_id=p_run;
 DELETE p FROM timetable_periods p JOIN timetable_sessions s USING(session_id) WHERE s.run_id=p_run;
 DELETE FROM timetable_sessions WHERE run_id=p_run;
 DELETE FROM timetable_runs WHERE run_id=p_run;
 SET @campus_delete_run=NULL;
 -- Caller commits or rolls back the complete deletion.
END$$
DELIMITER ;
